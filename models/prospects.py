from flectra import models, fields, api, _
from flectra.exceptions import UserError
from flectra.addons.mail.models.mail_mail import MailMail
from flectra.addons.mail.models.mail_message import Message
import re
import unicodedata
import secrets
import logging
_logger = logging.getLogger(__name__)

from bs4 import BeautifulSoup

from flectra.http import request


class MailThread(models.AbstractModel):
    _inherit = 'mail.thread'


class MailMessage(models.Model):
    _inherit = 'mail.message'

    def set_user_from_reference(self, referenc, lead=None):
        ''' Méthode pour attribuer un utilisateur en fonction de la valeur de la reference,
        si pas de référence, retourne le user_id du chef d'équipe et si pas de chef d'équipe, le vendeur par défaut (voir configuration/crm)
        met aussi à jour le champ collab_reference du lead True si le collaborateur est trouvé dans la référence et False sinon'''
        if referenc:
            # Log pour debug
            print("Processing reference for commercial assignment: %s", referenc)

            # Extraire les lettres du début jusqu'au premier chiffre
            match = re.match(r'^[A-Za-z]+', referenc)
            if match:
                prefix = match.group(0)
                print("Extracted prefix: %s", prefix)

                # Rechercher le partner avec cette abréviation
                partner = self.env['res.partner'].search([
                    ('abrev_apimo', '=ilike', prefix)  # Ajout de ilike pour une recherche insensible à la casse
                ], limit=1)

                if partner:
                    user = self.env['res.users'].search([('partner_id', '=', partner.id)], limit=1)
                    print("Found user: %s (ID: %s)", user.name if user else 'None', user.id if user else 'None', "Référence:", referenc if referenc else 'none')
                    if user:
                        collab_reference = True
                        return user.id, collab_reference
                else:
                    collab_reference = False
                    print("No partner found for prefix: %s", prefix)
                    #return self.get_lead_team_manager(), collab_reference
                    # Utiliser le lead passé en paramètre pour récupérer l'équipe et le responsable
                    if lead and lead.team_id and lead.team_id.user_id:
                        return lead.team_id.user_id.id, collab_reference
                    else:
                        return int(self.env['ir.config_parameter'].sudo().get_param(
                            'vendeur_default_user') or 0) or False, collab_reference


            else:
                collab_reference = False
                print("No prefix found in reference: %s", referenc)
                # Utiliser le lead passé en paramètre pour récupérer l'équipe et le responsable
                if lead and lead.team_id and lead.team_id.user_id:
                    return lead.team_id.user_id.id, collab_reference
                else:
                    return int(self.env['ir.config_parameter'].sudo().get_param(
                        'vendeur_default_user') or 0) or False, collab_reference

        collab_reference = False
        print("No reference provided")

        # Utiliser le lead passé en paramètre pour récupérer l'équipe et le responsable
        if lead and lead.team_id and lead.team_id.user_id:
            return lead.team_id.user_id.id, collab_reference
        else:
            return int(self.env['ir.config_parameter'].sudo().get_param(
                'vendeur_default_user') or 0) or False, collab_reference

    def process_incoming_emails(self, records):
        """Méthode principale qui gère le routage des emails selon leur type"""
        _logger.info("Processing incoming message")

        # Si records est un seul record, le convertir en recordset
        if isinstance(records, models.Model):
            records = records._ids

        # Si c'est un booléen, retourner
        if isinstance(records, bool):
            return True

        # Récupérer les serveurs configurés pour le processus simple
        ICP = self.env['ir.config_parameter'].sudo()
        simple_fetchmail_ids_str = ICP.get_param('simple_lead_fetchmail_ids', default='')
        simple_fetchmail_ids = [int(id) for id in simple_fetchmail_ids_str.split(',') if
                                id] if simple_fetchmail_ids_str else []

        _logger.info("Serveurs configurés pour processus simple: %s", simple_fetchmail_ids)

        for record in self.browse(records):
            # Vérifions si ce message a déjà été traité
            if record.message_type in ['notification', 'user_notification']:
                _logger.info("Skipping notification message %s", record.id)
                continue
            if not record.subject:
                continue

            lead = self._get_crm_lead(record)

            # Vérifier si l'email provient d'un serveur configuré pour le processus simple
            if lead and lead.team_id:
                # Méthode simplifiée : chercher par l'alias email de l'équipe
                should_use_simple_process = False

                if lead.team_id.alias_id and lead.team_id.alias_id.alias_name:
                    # Construire l'email complet de l'alias
                    alias_email = lead.team_id.alias_id.alias_name + '@' + lead.team_id.alias_id.alias_domain
                    _logger.info("Alias email de l'équipe: %s", alias_email)

                    # Chercher les serveurs fetchmail dont l'utilisateur correspond à cet alias
                    for fetchmail_id in simple_fetchmail_ids:
                        fetchmail = self.env['fetchmail.server'].browse(fetchmail_id)
                        if fetchmail and fetchmail.user:
                            # Comparer l'email du serveur avec l'alias de l'équipe
                            if fetchmail.user.lower() == alias_email.lower():
                                should_use_simple_process = True
                                _logger.info("Serveur fetchmail trouvé: %s pour alias %s", fetchmail.name, alias_email)
                                break

                # Si le processus simple doit être utilisé
                if should_use_simple_process:
                    _logger.info("Utilisation du processus simple pour le lead %s", lead.id)
                    self.process_simple_lead(record, lead)
                    continue

            # Processus annonces (comportement actuel)
            subject_keywords = [
                "sur leboncoin",
                "Un acquéreur est intéressé par un de vos biens",
                "Figaro Immobilier vous adresse un contact"
            ]

            if any(keyword in record.subject for keyword in subject_keywords):
                if "sur leboncoin" in record.subject:
                    _logger.info("Processing Leboncoin email")
                    self.process_leboncoin(record)
                elif "Un acquéreur est intéressé par un de vos biens" in record.subject:
                    _logger.info("Processing seloger email")
                    self.process_seloger(record)
                elif "Figaro Immobilier vous adresse un contact" in record.subject:
                    _logger.info("Processing figaro email")
                    self.process_figaro(record)
            else:
                # Ne traiter que les messages liés à des leads existants
                if lead:
                    _logger.warning("Processing Unknown email type: %s", record.subject)
                    self.process_other(record)

        return True


    def process_leboncoin(self, record):
        """Process Leboncoin emails"""
        lead = self._get_crm_lead(record)
        if lead:
            parsed_info = self.parse_leboncoin_email(record.body, record.subject)
            if parsed_info:
                self.update_lead_with_info(lead, parsed_info)

    def process_seloger(self, record):
        lead = self._get_crm_lead(record)
        if lead:
            parsed_info = self.parse_seloger_email(record.body)
            if parsed_info:
                self.update_lead_with_info(lead, parsed_info)

    def process_figaro(self, record):
        lead = self._get_crm_lead(record)
        if lead:
            parsed_info = self.parse_figaro_email(record.body, record.subject)
            if parsed_info:
                self.update_lead_with_info(lead, parsed_info)

    def process_other(self, record):
        lead = self._get_crm_lead(record)

        if lead and not lead['annonce']:
            valeurs = {
                'type': 'lead'
            }
            default_stage = self.env['ir.config_parameter'].sudo().get_param('annonce_default_stage')
            if default_stage:
                valeurs['stage_id'] = int(default_stage)
            lead.with_context(mail_auto_subscribe_no_notify=True, tracking_disable=True).write(valeurs)

    def process_simple_lead(self, record, lead, team=None):
        """Processus simple : convertir en opportunité avec première étape de l'équipe"""

        # Utiliser l'équipe fournie ou celle du lead
        target_team = team or lead.team_id

        if not target_team:
            _logger.warning("Lead %s n'a pas d'équipe commerciale", lead.id)
            return False

        _logger.info("Processing simple lead for team: %s (ID=%s)", target_team.name, target_team.id)

        # Récupérer le chef d'équipe ou le vendeur par défaut
        user_id = False
        if target_team.user_id:
            user_id = target_team.user_id.id
            _logger.info("Chef d'équipe trouvé: %s (ID=%s)", target_team.user_id.name, user_id)
        else:
            # Fallback sur le vendeur par défaut
            default_user_partner_id = int(self.env['ir.config_parameter'].sudo().get_param(
                'vendeur_default_user', default=0))
            if default_user_partner_id:
                default_user = self.env['res.users'].search([
                    ('partner_id', '=', default_user_partner_id)
                ], limit=1)
                if default_user:
                    user_id = default_user.id
                    _logger.info("Vendeur par défaut utilisé: %s (ID=%s)", default_user.name, user_id)

        # Récupérer la première étape de l'équipe
        company_id = target_team.company_id.id if target_team.company_id else self.env.company.id

        stage = self.env['crm.stage'].search([
            ('team_ids', 'in', [target_team.id]),
            '|',
            ('company_id', '=', company_id),
            ('company_id', '=', False)
        ], order='sequence asc', limit=1)

        if not stage:
            stage = self.env['crm.stage'].search([
                ('team_ids', '=', False),
                '|',
                ('company_id', '=', company_id),
                ('company_id', '=', False)
            ], order='sequence asc', limit=1)

        if not stage:
            _logger.error("Aucune étape trouvée pour l'équipe %s", target_team.name)
            return False

        _logger.info("Étape trouvée: %s (id=%s) pour l'équipe %s",
                     stage.name, stage.id, target_team.name)

        # Mettre à jour le lead avec l'équipe, l'utilisateur et l'étape
        update_values = {
            'type': 'opportunity',
            'team_id': target_team.id,
            'user_id': user_id if user_id else False,
            'company_id': company_id,
            'stage_id': stage.id,
        }

        _logger.info("Valeurs de mise à jour: %s", update_values)

        try:
            lead.with_context(
                mail_notrack=True,
                tracking_disable=True,
                no_reset_password=True,
                mail_auto_subscribe_no_notify=True,
                mail_create_nosubscribe=True
            ).write(update_values)

            _logger.info("Lead %s mis à jour: équipe=%s, user=%s, étape=%s, company=%s",
                         lead.id, target_team.name,
                         target_team.user_id.name if target_team.user_id else 'None',
                         stage.name, company_id)
            return True
        except Exception as e:
            _logger.error("Erreur lors de la mise à jour du lead: %s", str(e))
            return False

    def _get_crm_lead(self, record):
        return self.env['crm.lead'].search([('id', '=', record.res_id)], limit=1)

    def get_lead_team_manager(self):
        # Vérifier si le message est lié à un lead
        print('get_lead_team_manager', self.model, self.res_id)
        if self.model == 'crm.lead' and self.res_id:
            # Récupérer le lead associé au message
            lead = self.env['crm.lead'].browse(self.res_id)

            # Vérifier si le lead a une équipe
            if lead.team_id:
                # Récupérer l'équipe
                team = lead.team_id
                print('team: ', team)
                # Vérifier si l'équipe a un responsable et retourner son ID
                if team.user_id:
                    print('team.user_id: ', team.user_id)
                    return team.user_id.id
                else: #si pas de chef d'équipe, on retourne le vendeur par defaut
                    print('vendeur_default_user: ', self.env['ir.config_parameter'].sudo().get_param('vendeur_default_user'))
                    return int(self.env['ir.config_parameter'].sudo().get_param('vendeur_default_user')) or False

        print('get_lead_team_manager: False')

        return False


    def update_lead_with_info(self, lead, parsed_info):
        # Vérifions si parsed_info contient des données valides
        if not any(parsed_info.values()):
            _logger.warning("No valid data found in parsed_info, skipping update")
            return False
        reference = parsed_info.get('Référence')
        collab_reference = False
        if reference:
            user_id, collab_reference = self.set_user_from_reference(reference, lead)
        else:
            # Si pas degetReference, on utilise le vendeur par défaut et on indique qu'il n'y a pas de collabcollab_reference = False
            if lead.team_id and lead.team_id.user_id:
                user_id = lead.team_id.user_id.id
                collab_reference = False
                _logger.info("Using team manager as user_id: %s", user_id)
            else:
                # Si pas de chef d'équipe, on utilise le vendeur par défaut
                user_id = int(self.env['ir.config_parameter'].sudo().get_param('vendeur_default_user') or 0) or False
                collab_reference = False
        print("user_id: ", user_id)
        _logger.info("Updating lead with info: %s", parsed_info)
        _logger.info("Assigned user_id: %s", user_id)
        _logger.info("Parsed_info: %s", parsed_info)
        stage_id = int(self.env['ir.config_parameter'].get_param('annonce_default_stage'))
        # Séparons les valeurs de mise à jour en deux dictionnaires
        price_annonce = parsed_info.get('Prix')
        location_annonce = False
        if price_annonce:
            # Nettoyer la chaîne de prix
            clean_price = price_annonce.replace('€', '').replace('\u202f', '').replace(' ', '').strip()

            # Tenter de convertir en entier, sinon retourner 0
            nbre_price = int(clean_price) if clean_price.isdigit() else 0

            # Vérifier si le prix est dans la plage souhaitée
            location_annonce = 0 < nbre_price < 5000

            if nbre_price == 0:
                _logger.warning(f"Impossible de convertir le prix: {price_annonce}")

        user_update = {}
        update_values = {
            'contact_name': parsed_info.get('Nom'),
            'email_from': parsed_info.get('E-mail'),
            'mobile': parsed_info.get('Téléphone'),
            'description': parsed_info.get('Description'),
            'price_annonce': parsed_info.get('Prix'),
            'url_annonce': parsed_info.get('Lien'),
            'reference_annonce': reference,
            'ville_annonce': parsed_info.get('Ville'),
            'type': 'opportunity',
            'annonce': True,
            'source': parsed_info.get('Source'),
            'user_id': user_id if user_id else False, # ou lead.user_id.id
            'color': '9',
            'stage_id': stage_id,
            'location_annonce': location_annonce,
            'collab_reference': collab_reference
        }
        # Ne mettons à jour que les valeurs non-None
        update_values = {k: v for k, v in update_values.items() if v is not None}

        try:
            # Appliquons toutes les modifications en une seule fois avec tracking désactivé
            lead.with_context(
                mail_notrack=True,
                tracking_disable=True,
                no_reset_password=True,
                mail_auto_subscribe_no_notify=True,
                mail_create_nosubscribe=True
            ).write(update_values)

            _logger.info("Lead successfully updated with values: %s", update_values)

            # Envoyons l'email de mise à jour
            lead.send_update_information_email()
            return True
        except Exception as e:
            _logger.error("Error updating lead: %s", str(e))
            return False

        #lead.with_context(mail_notrack=True).send_update_information_email()

    def parse_leboncoin_email(self, email_html, subject):
        patterns = {
            "Nom": r"<span style=\"color:#8191a0\">Nom : </span><strong>(.*?)</strong>",
            "E-mail": r"<span style=\"color:#8191a0\">E-mail : </span><strong>(.*?)</strong>",
            "Téléphone": r"<span style=\"color:#8191a0\">Téléphone : </span><strong>(.*?)</strong>",
            "Ville": r"<span style=\"color:#8191a0\">Ville : </span><strong>(.*?)</strong>",
            # Modification de la regex pour la description (message du prospect)
            "Description": r"<p style=\"border:solid 1px #cad1d9; margin:24px 0 0 0; padding:30px 22px\">\s*<strong>« (.*?) »</strong>",
            # Modification de la regex pour le prix
            "Prix": r"<span style=\"color:#1a1a1a\">([\d\s]+€)</span>",
            "Référence": r"<span style=\"color:#8191a0\">Référence : </span>(\w+)",
            "Lien": r"<span style=\"color:#8191a0\">Lien : </span><a href=\"(.*?)\"",
            # Ajout de l'image de l'annonce
            "Image": r"<img src=\"(https://img\.leboncoin\.fr/api/.*?)\".*?alt=\"image de l'annonce\""
        }

        parsed_data = self._extract_with_patterns(email_html, patterns)
        parsed_data['Source'] = "LeBonCoin"

        # Log pour debug
        _logger.info("Parsed LeBonCoin data: %s", parsed_data)

        return parsed_data

    def parse_seloger_email(self, email_html):
        patterns = {
            "Nom": r"(?<=<strong>)(.*?)(?= s'intéresse à ce bien)",
            "E-mail": r"mailto:(.*?)\">",
            "Téléphone": r"tel:([\d\s\-\(\)]+)",
            "Description": r"Maison •.*?</span>",
            # Nouvelle regex pour le prix
            "Prix": r"<strong>(\d{1,3}(?:\s?\d{3})*\s*€)",
            # Nouvelle regex pour extraire la ville et le code postal
            "Ville": r"<strong>([\w\s-]+),\s*\d{5}</strong>",
            # Modification de la regex pour la référence
            "Référence": r"Ref\. de l'annonce : ([^<]+)"
        }
        parsed_data = self._extract_with_patterns(email_html, patterns)
        # Nettoyage de la ville (enlever le code postal si présent)
        if parsed_data.get('Ville'):
            parsed_data['Ville'] = parsed_data['Ville'].split(',')[0].strip()

        parsed_data['Source'] = "SeLoger"
        # Nettoyage des données
        chaine_parasite = '" style="text-decoration:none; color:#656d78'
        if chaine_parasite in parsed_data['E-mail']:
            parsed_data['E-mail'] = parsed_data['E-mail'].split(chaine_parasite)[0]

        # Log pour debug
        _logger.info("Parsed SeLoger data: %s", parsed_data)

        return parsed_data

    def parse_figaro_email(self, email_html, subject):
        patterns = {
            "E-mail": r"Email : <br>\s*<a href=\"mailto:([^\"]+)\"",
            "Téléphone": r"Téléphone : <br><a href=\"tel:([^\"]+)\"",
            # Nouveau pattern pour récupérer le message du prospect
            "Description": r"Son message : <br><strong>([^<]+)</strong>",
            "Ville": r"<p>(\d{5})</p>",
            "Lien": r"<p style=\"margin-top:12px\"><a href=\"([^\"]+)\"",
            "Image": r"<img width=\"100%\" src=\"([^\"]+)\"",
            #"Référence": r"votre annonce <strong>([^<]+)</strong>",
            # Patterns corrigés pour le nom et le prix
            "Nom": r"Nom : <br><strong>([^<]+)</strong>",
            "Prix": r"<p><strong>(\d{1,3}(?:\s?\d{3})*\s*€)</strong>"
        }

        parsed_data = self._extract_with_patterns(email_html, patterns)

        # Extraire la référence du sujet
        ref_match = re.search(r'Annonce ([A-Z0-9\-]+)', subject)
        if ref_match:
            parsed_data['Référence'] = ref_match.group(1)
            _logger.info("Référence trouvée dans le sujet: %s", parsed_data['Référence'])
        else:
            # Tentative de récupération dans le corps du mail comme fallback
            ref_match_body = re.search(r'votre annonce <strong>([^<]+)</strong>', email_html)
            if ref_match_body:
                parsed_data['Référence'] = ref_match_body.group(1)
                _logger.info("Référence trouvée dans le corps: %s", parsed_data['Référence'])

        # Si le prix n'est pas trouvé avec le premier pattern, essayons une autre approche
        if not parsed_data.get('Prix'):
            prix_match = re.search(r'<strong>(\d{1,3}(?:\s?\d{3})*\s*€)</strong>\s+[\d\.,]+€/m²', email_html)
            if prix_match:
                parsed_data['Prix'] = prix_match.group(1)
                _logger.info(f"Prix trouvé avec pattern alternatif: {parsed_data['Prix']}")

        # Si le nom n'est pas trouvé avec le premier pattern, essayons une autre approche
        if not parsed_data.get('Nom'):
            nom_match = re.search(r'<td>\s*<p>\s*Nom\s*:\s*<br>\s*<strong>([^<]+)</strong>', email_html)
            if nom_match:
                parsed_data['Nom'] = nom_match.group(1).strip()
            else:
                parsed_data['Nom'] = ''

        # Nettoyage des données
        if not parsed_data.get('Téléphone'):
            parsed_data['Téléphone'] = ''

        parsed_data['Source'] = "Figaro Immobilier"

        # Log pour debug
        _logger.info("Données Figaro parsées: %s", parsed_data)

        return parsed_data

    def _extract_with_patterns(self, email_html, patterns):
        parsed_data = {}
        for key, pattern in patterns.items():
            try:
                match = re.search(pattern, email_html, re.DOTALL)
                if match:
                    # Vérifie que le groupe de capture existe
                    if match.lastindex:  # Vérifie si des groupes de capture sont présents
                        parsed_data[key] = match.group(1).strip()
                    else:
                        _logger.warning(f"Aucun groupe de capture trouvé pour la clé '{key}' avec le motif : {pattern}")
                        parsed_data[key] = None
                else:
                    parsed_data[key] = None
            except IndexError as e:
                _logger.error(f"Erreur d'IndexError pour la clé '{key}' avec le motif : {pattern}")
                parsed_data[key] = None
            except Exception as e:
                _logger.error(f"Erreur inattendue pour la clé '{key}': {str(e)}")
                parsed_data[key] = None
        return parsed_data



class CrmLead(models.Model):
    _inherit = 'crm.lead'
    annonce = fields.Boolean("Annonce")
    source = fields.Char("Source")
    reference_annonce = fields.Char("Référence")
    url_annonce = fields.Char("Url")
    ville_annonce = fields.Char("Ville")
    description_annonce = fields.Char("Description")
    price_annonce = fields.Char("Prix")
    img_annonce = fields.Char("Image")
    maj_lead = fields.Boolean("Maj")
    motif_achat = fields.Selection([
        ('se_loger', 'Se loger'),
        ('investir', 'Investissement Locatif')
    ], string="Vous souhaitez acheter pour ?", default='se_loger')
    est_vendeur = fields.Boolean("Est vendeur")
    zip_vente = fields.Char("Code postal de vente")
    sector_id = fields.Many2one('crm.sector', 'Secteur')
    location_annonce = fields.Boolean("Location")

    def _default_access_token(self):
        return secrets.token_urlsafe(32)
    # Champ pour stocker le token unique pour le formulaire
    access_token = fields.Char(
        string="Token pour accès",
        default=_default_access_token,
        readonly=True,
        store=True,  # Important : stocke le champ dans la base de données
        copy=False  # Ne pas copier lors de la duplication d'un lead
    )




    def send_update_information_email(self): # envoi email pour les annonces
        #self = self.with_context(mail_notrack=True)  # Désactivons le tracking pour cet envoi
        _logger.info('Tentative d envoi de l email')

        self.ensure_one()

        # Get base_url safely without relying on request object
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        #base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')
        update_url = f"{base_url}/strategimmo2/update_lead/{self.access_token}"
        img_annonce = self.img_annonce
        flectrabot_partner = self.env['res.partner'].search([('name', '=', 'FlectraBot')])
        template = self.env['mail.template'].sudo().search(
            [('name', '=', 'Confirmation fiche annonce')],
            limit=1
        )

        if not template:
            _logger.error("Email template 'Confirmation fiche annonce' not found")
            return False

        try:
            # Préparez le contexte pour le rendu du template
            ctx = {
                'update_url': update_url,
                'img_annonce': img_annonce,
                'default_model': 'crm.lead',
                'default_res_id': self.id,
                'default_use_template': True,
                'force_send':True,
                'mail_notify_author': True, # Add this to avoid potential permission issues
                # Ajout pour le chatter
                'mail_post_autofollow': True,
                'mail_create_nosubscribe': True,  # Pour permettre les abonnements
                'tracking_disable': True,
                'mail_auto_subscribe_no_notify': True,
                # Assurons-nous que le lead est accessible dans le template
                'lead': self,
            }
            # Utilisez with_context pour passer les variables au template
            email_values = {
                'email_from': template.email_from,
                'subject': template.subject,
                'email_to': self.email_from,  # ou lead.email_from
                'model': 'crm.lead',
                'res_id': self.id,
                # Ajout pour le chatter
                'auto_delete': False,
                'message_type': 'comment',
                'subtype_id': self.env.ref('mail.mt_note').id,  # Type de message dans le chatter
                'notification': False,
                'reply_to': False,
                'author_id': flectrabot_partner.id
                #'record_name': self.name,  # Nom du record dans le message

            }

            # Envoyez l'email avec le contexte with proper error handling
            template.with_context(**ctx).send_mail(
                self.id,
                force_send=True,
                raise_exception=False,
                email_values=email_values
            )
            _logger.info("Email sent successfully with lead data")
            return True
        except Exception as e:
            _logger.error("Erreur lors de l'envoi de l'email: %s", str(e))
            return False
