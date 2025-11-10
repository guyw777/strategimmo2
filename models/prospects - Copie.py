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

    def set_user_from_reference(self, reference):
        if reference:
            # Log pour debug
            _logger.info("Processing reference for commercial assignment: %s", reference)

            # Extraire les lettres du début jusqu'au premier chiffre
            match = re.match(r'^[A-Za-z]+', reference)
            if match:
                prefix = match.group(0)
                _logger.info("Extracted prefix: %s", prefix)

                # Rechercher le partner avec cette abréviation
                partner = self.env['res.partner'].search([
                    ('abrev_apimo', '=ilike', prefix)  # Ajout de ilike pour une recherche insensible à la casse
                ], limit=1)

                if partner:
                    user = self.env['res.users'].search([('partner_id', '=', partner.id)], limit=1)
                    _logger.info("Found user: %s (ID: %s)", user.name if user else 'None', user.id if user else 'None')
                    if user:
                        return user.id
                else:
                    _logger.warning("No partner found for prefix: %s", prefix)

            else:
                _logger.warning("No prefix found in reference: %s", reference)

        return False

    def process_incoming_emails(self, records):
        """Méthode principale qui gère le routage des emails selon leur type"""
        _logger.info("Processing incoming message")
        for record in records:
            # Vérifions si ce message a déjà été traité
            if record.message_type in ['notification', 'user_notification']:
                _logger.info("Skipping notification message %s", record.id)
                return True
            if "sur leboncoin" in record.subject:
                _logger.info("Processing Leboncoin email")
                self.process_leboncoin(record)
                return True
            elif "Un acquéreur est intéressé par un de vos biens" in record.subject:
                _logger.info("Processing seloger email")
                self.process_seloger(record)
                return True
            elif "Figaro Immobilier vous adresse un contact" in record.subject:
                _logger.info("Processing figaro email")
                self.process_figaro(record)
                return True
            else:
                _logger.warning("Processing Unknown email type: %s", record.subject)
                self.process_other(record)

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
        if lead:
            vals['type'] = 'lead'
            default_stage = request.env['ir.config_parameter'].sudo().get_param('annonce_default_stage')
            if default_stage:
                vals['stage_id'] = int(default_stage)
        lead.write(vals)

    def _get_crm_lead(self, record):
        return self.env['crm.lead'].search([('id', '=', record.res_id)], limit=1)

    def update_lead_with_info(self, lead, parsed_info):
        # Vérifions si parsed_info contient des données valides
        if not any(parsed_info.values()):
            _logger.warning("No valid data found in parsed_info, skipping update")
            return False
        reference = parsed_info.get('Référence')
        user_id = self.set_user_from_reference(reference) if reference else False
        _logger.info("Updating lead with info: %s", parsed_info)
        _logger.info("Assigned user_id: %s", user_id)
        _logger.info("Parsed_info: %s", parsed_info)
        stage_id = int(self.env['ir.config_parameter'].get_param('annonce_default_stage'))
        # Séparons les valeurs de mise à jour en deux dictionnaires
        price_annonce = parsed_info.get('Prix')
        nbre_price = int(price_annonce.replace('€', '').strip())
        if 0 < nbre_price < 5000:
            location_annonce = True
        else:
            location_annonce = False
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
            'location_annonce': location_annonce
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




    def send_update_information_email(self):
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
