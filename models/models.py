# -*- coding: utf-8 -*-

from flectra import models, fields, api, _, tools
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import logging
_logger = logging.getLogger(__name__)


#class strategimmo_res_partner(models.Model):
#    _name = 'res.partner'
#    _inherit = 'res.partner'
#    _description = 'res.partner'
#    is_collaborateur = fields.Boolean(string="Collaborateur?")


class strategimmo_crm_activitepro(models.Model):
    _name = 'crm.activitepro'

    name = fields.Char(string="Activité", required=True)


class strategimmo_crm_typeprospect(models.Model):
    _name = 'crm.typeprospect'

    name = fields.Char(string="Type Prospect", required=True)


class strategimmo_crm_dm_classification(models.Model):
    _name = 'crm.dm_classification'

    name = fields.Char(string="Classification", required=True)


#class strategimmo_crm_dm_type(models.Model):
#    _name = 'crm.dm_type'
#
#    name = fields.Char(string="Type", required=True)

class strategimmo_crm_dm_categorie(models.Model):
    _name = 'crm.dm_categorie'

    name = fields.Char(string="Catégorie", required=True)

class strategimmo_crm_prod_type(models.Model):
    _name = 'crm.prod_type'

    name = fields.Char(string="Type", required=True)

class strategimmo_crm_prod_categorie(models.Model):
    _name = 'crm.prod_categorie'

    name = fields.Char(string="Catégorie", required=True)

class strategimmo_crm_prod_etape(models.Model):
    _name = 'crm.prod_etape'

    name = fields.Char(string="Étape", required=True)


class strategimmo_crm_langue(models.Model):
    _name = 'crm.langue'

    name = fields.Char(string="Langue", required=True)

class collab(models.Model):
    _inherit = 'res.partner'
    is_collab = fields.Boolean(string="Est Collaborateur?")
    en_fonction = fields.Boolean(string="En fonction", default="True")

class CrmLead(models.Model):
    _name = 'crm.lead'
    _inherit = 'crm.lead'
    _description = 'crm.lead'
    reference = fields.Char("Référence") #id
    agence = fields.Char("Agence du prospect")
    type_prospect = fields.Many2one(comodel_name="crm.typeprospect", string="Type de prospect", required=False)
    contact_name = fields.Char(string="Nom du contact")
    # contact_prenom1 = fields.Char(string="Prénom du contact 1", required=False)
    # profession1 = fields.Char(string="Profession du contact 1", required=False)
    #telecopie = fields.Char(string="Télécopie", required=False)
    #naissance1 = fields.Date(string="Date Naissance", required=False)
    #lieu1 = fields.Char(string="Lieu Naissance", required=False)
    #nationalite1 = fields.Many2one(comodel_name="res.country", string="Nationalité", required=False,
    #                               ondelete="set NULL")
    #langue1 = fields.Many2one(comodel_name="crm.langue", string="Langue", required=False)
    #title2 = fields.Many2one(comodel_name="res.partner.title", string="Civilité", required=False, ondelete="set NULL")
    #contact_name2 = fields.Char(string="Nom", required=False)
    # contact_lastname2 = fields.Char(string="Prénom", required=False)
    #profession2 = fields.Char(string="Profession", required=False)
    #email2 = fields.Char(string="Email", required=False)
    mobile2 = fields.Char(string="Mobile2", required=False)
    #naissance2 = fields.Date(string="Date Naissance", required=False)
    #lieu2 = fields.Char(string="Lieu Naissance", required=False)
    #nationalite2 = fields.Many2one(comodel_name="res.country", string="Nationalité", required=False,
    #                               ondelete="set NULL")
    #proprio = fields.Boolean(string="Propriétaire?")
    #proprio_actif = fields.Boolean(string="Propriétaire Actif?")
    #demandeur = fields.Boolean(string="Demandeur?")
    #demandeur_actif = fields.Boolean(string="Demandeur Actif?")
    #fournisseur = fields.Boolean(string="Fournisseur?")
    #activite_pro = fields.Many2one(comodel_name="crm.activitepro", string="Activité", required=False)
    #mailing = fields.Boolean(string="Abonné Mailing?")
    #e_mailing = fields.Boolean(string="Abonné e-mailing?")
    #magazine = fields.Boolean(string="Abonné Magazine?")
    #    langue1 = fields.Many2one(comodel_name="crm.langue", string="Langue Ct1", required=False)
    #langue2 = fields.Many2one(comodel_name="crm.langue", string="Langue 2", required=False)
    #extranet = fields.Boolean(string="Extranet?")
    date_cree = fields.Date(string="Créé le:")
    date_maj = fields.Date(string="Mis à jour le:")
    demand = fields.Boolean(string="Demande?")
    produit = fields.Boolean(string="Produit?")
    #origine = fields.Char(string="Origine")
    #origine2 = fields.Char(string="Origine précise")
    # champs demande
    dm_classification = fields.Many2one(comodel_name="crm.dm_classification", string="Classification", required=False)
    #dm_co_agence = fields.Char(string="Co-agence")
    dm_categorie = fields.Many2one(comodel_name="crm.dm_categorie", string="Catégorie", required=False)
    #cat_demande = fields.Char(string="Catégorie")
    #dm_type = fields.Many2one(comodel_name="crm.dm_type", string="Type", required=False)
    #dm_type = fields.Char(string="Type")
    #dm_prix_min = fields.Float(string="Prix min.")
    #dm_prix_max = fields.Float(string="Prix max.")
    #dm_monnaie = fields.Char(string="Monnaie", default="EUR")
    #dm_pieces = fields.Char(string="Pièces")
    #dm_surface_min = fields.Float(string="Surface min.")
    #dm_surface_max = fields.Float(string="Surface max.")
    #dm_unite = fields.Char(string="Unité", default="Mètre carré")
    #dm_ville = fields.Char(string="Ville")
    #dm_quartier = fields.Char(string="Quartier")
    #dm_action = fields.Date(string="Action")
    #dm_commentaire = fields.Text(string="Commentaire")
    #dm_criteres_compl = fields.Text(string="Critères complémentaires")
    #champs produit
    prod_etape = fields.Many2one(comodel_name="crm.prod_etape", string="Étape", required=False)
    #cat_produit = fields.Char(string="Catégorie")
    prod_categorie = fields.Many2one(comodel_name="crm.prod_categorie", string="Catégorie", required=False)
    prod_type = fields.Many2one(comodel_name="crm.prod_type", string="Type", required=False)
    #prod_rue = fields.Char(string="Adresse")
    #prod_rue2 = fields.Char(string="Adresse suite")
    #prod_residence = fields.Char(string="Résidence")
    #prod_ville = fields.Char(string="Ville")
    #prod_quartier = fields.Char(string="Quartier")
    #prod_pays = fields.Many2one(comodel_name="res.country", string="Nationalité", required=False,
    #                               ondelete="set NULL")
    #prod_co_agent = fields.Char(string="Co Agent")
    #prod_prix = fields.Float(string="Prix")
    #prod_montant_proprio = fields.Integer(string="Montant Propriétaire")
    #prod_monnaie = fields.Char(string="Monnaie", default="EUR")
    #prod_pieces = fields.Integer(string="Pièces")
    #prod_chambre = fields.Integer(string="Chambres")
    #prod_surface = fields.Float(string="Surface")
    #prod_unite = fields.Char(string="Unité", default="Mètre carré")
    #prod_numero_clef = fields.Char(string="Numéro de clé")
    #prod_origine = fields.Char(string="Origine")
    #prod_origine2 = fields.Char(string="Origine précise")
    #prod_honoraire_proprietaire = fields.Float(string="Honoraire Propriétaire")
    #prod_honoraire_acheteur = fields.Float(string="Honoraire Acheteur")
    #prod_mandat_type = fields.Char(string="Mandat")
    #prod_mandat_reference = fields.Char(string="Référence")
    #prod_debut_mandat = fields.Date(string="Début Mandat")
    #prod_fin_mandat = fields.Date(string="Fin Mandat")
    #prod_etage = fields.Char(string="Étage")
    #prod_montant = fields.Float(string="Montant Compromis")
    #prod_date_compromis = fields.Date(string="Date compromis")
    mail_texte = fields.Text(string="Texte de mailing")
    mail_civil = fields.Text(string="Civilité de mailing")
    societe_nom = fields.Text(string="Société", compute="_compute_societe_nom",)
    societe_phone = fields.Text(string="Téléphone", compute="_compute_societe_nom",)
    societe_street = fields.Text(string="Rue", compute="_compute_societe_nom", )
    societe_street2 = fields.Text(string="Rue (suite)", compute="_compute_societe_nom", )
    societe_city = fields.Text(string="Ville", compute="_compute_societe_nom", )
    societe_zip = fields.Text(string="Code Postal", compute="_compute_societe_nom", )
    nom_ctct_ste = fields.Text(string="Contact", compute="_compute_societe_nom")
    fct_ctct_ste = fields.Text(string="Poste", compute="_compute_societe_nom")
    ste_website = fields.Text(string="Site Web", compute="_compute_societe_nom")
    apimo = fields.Boolean(string="Apimo", default=False)
    ap_agent = fields.Char(string="Collaborateur Apimo")
    ap_titre = fields.Char(string="Titre")
    cree_par = fields.Char(string="Cree par (Apimo)")
    date_cree = fields.Date(string="Date de création Apimo")
    date_cree_an = fields.Boolean(string="Créé moins d'un an", compute="_compute_date_cree_an", store=True)
    date_cree_dif = fields.Integer(string="Créé depuis X jours", compute="_compute_date_cree_dif", store=True)
    maj_par = fields.Char(string="Modifie par (Apimo)")
    date_maj = fields.Date(string="Date de modification Apimo")
    date_maj_an = fields.Boolean(string="Modifié moins d'un an", compute="_compute_date_maj_an", store=True)
    #contacts_count = fields.Integer(string="Nombre de contacts", compute='_compute_contacts_count', store=True )
    financement = fields.Boolean(string="Financement", default=False)
    collab_reference = fields.Boolean(string="Le Collaborateur vient de la référence", default=True)
    origin_user_id = fields.Many2one('res.users', string="Commercial d'origine")
    financement_lead_id = fields.Many2one('crm.lead', string="Opportunité de financement liée")
    is_financement_lead = fields.Boolean(string="Est une opportunité de financement", default=False)
    financement_state = fields.Selection([
        ('new', 'Nouveau'),
        ('won', 'Gagné'),
        ('lost', 'Perdu')
    ], string="État du financement", default='new')
    financement_icon = fields.Char(string="Icône de financement", compute='_compute_financement_icon')

    def get_mass_mailing_update_url(self):
        """Retourne l'URL de mise à jour pour MassMailing"""
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        return f"{base_url}/strategimmo2/mass_mailing_update/{self.access_token}"

    @api.depends('financement_state', 'financement_lead_id', 'financement')
    def _compute_financement_icon(self):
        for lead in self:
            # Ajoutez un journal pour le débogage
            _logger.info(
                "Calcul icône financement pour %s: financement=%s, financement_lead_id=%s, financement_state=%s",
                lead.name, lead.financement, lead.financement_lead_id, lead.financement_state)
            print("Calcul icône financement pour lead N°:",lead.id, ' /lead.financement: ', lead.financement, ' /lead.financement_lead_id: ',lead.financement_lead_id, ' /lead.financement_state: ',lead.financement_state)
            print("etape: ",lead.financement_state)
            print("stage is_won: ",lead.stage_id.is_won)
            print("stage is_lost: ",lead.stage_id.is_lost)
               # lead.name, lead.financement, lead.financement_lead_id, lead.financement_state)
            if not lead.financement or not lead.financement_lead_id:
                lead.financement_icon = False
                print('lead.financement_icon est False')
                continue

            if lead.financement_lead_id and lead.financement_lead_id.stage_id:
                stage_financement = lead.financement_lead_id.stage_id
                print("stage_financement:", stage_financement)
                if stage_financement.is_won:
                    lead.financement_icon = '<span class="fa fa-address-card-o text-success"></span>'
                    print('lead.financement_icon', lead.financement_icon)
                elif stage_financement.is_lost:
                    lead.financement_icon = '<span class="fa fa-address-card-o text-danger"></span>'
                    print('lead.financement_icon', lead.financement_icon)
                else:
                    lead.financement_icon = '<span class="fa fa-address-card-o text-warning"></span>'
                    print('lead.financement_icon', lead.financement_icon)
            else:
                # Cas où financement_lead_id n'a pas de stage_id défini
                lead.financement_icon = '<span class="fa fa-address-card-o text-warning"></span>'
                print('lead.financement_icon - stage non défini', lead.financement_icon)

    #@api.depends('date_cree')
    def _compute_date_future_18_months(self):
        for record in self:
            if record.date_cree:
                record.date_future_18_months = (datetime.now().date() - record.date_cree).days > 547
                #target_date = fields.Date.today() + relativedelta(months=18)
                #record.date_future_18_months = record.date_cree > target_date
            else:
                record.date_future_18_months = False

    date_future_18_months = fields.Boolean(
        string="Créé > 18 mois",
        compute='_compute_date_future_18_months',
        store=True
    )

    @api.onchange('financement')
    def _onchange_financement(self):
        if self.financement and not self.financement_lead_id and not self.is_financement_lead:
            return {
                'warning': {
                    'title': _('Financement'),
                    'message': _('Une opportunité de financement sera créée lors de la sauvegarde.')
                }
            }

    def write(self, vals):
        result = super(CrmLead, self).write(vals)
        # Si le financement vient d'être activé
        if 'financement' in vals and vals['financement'] is True:
            for lead in self:
                if not lead.is_financement_lead and not lead.financement_lead_id:
                    self.env['crm.lead'].create_financement_lead(lead.id)
        return result

    #def write(self, vals):
    #    result = super(CrmLead, self).write(vals)

        # Mise à jour de l'état du financement
    #    if 'stage_id' in vals and self.mapped('is_financement_lead'):
    #        for lead in self:
    #            original_lead = self.search([('financement_lead_id', '=', lead.id)], limit=1)
    #            if original_lead:
    #                # Mettre à jour l'état en fonction de l'étape
    #                if lead.stage_id.is_won:
    #                    original_lead.financement_state = 'won'
    #                elif lead.stage_id.is_lost:
    #                    original_lead.financement_state = 'lost'

    #    return result
    def _compute_date_cree_dif(self):
        for record in self:
            if record.date_cree:
                record.date_cree_dif = (datetime.now().date() - record.date_cree).days
            else:
                record.date_cree_dif = 0



    #@api.depends('date_cree')
    def _compute_date_cree_an(self):
        for record in self:
            if record.date_cree:
                record.date_cree_an = (datetime.now().date() - record.date_cree).days < 365
            else:
                record.date_cree_an = False

    #@api.depends('date_maj')
    def _compute_date_maj_an(self):
        for record in self:
            if record.date_maj:
                record.date_maj_an = (datetime.now().date() - record.date_maj).days < 365
            else:
                record.date_maj_an = False



    @api.model
    # masquer les champs de la liste des filtres personnalisés
    def fields_get(self, allfields=None, attributes=None):

        res = super().fields_get(allfields, attributes)

        hide_list = [ 'activity_exception_decoration', 'activity_exception_icon', 'magazine',  'telecopie',
                      'naissance1', 'expected_revenue', 'prorated_revenue',
                      'recurring_revenue', 'recurring_plan', 'recurring_revenue_monthly',
                      'recurring_revenue_monthly_prorated', 'date_closed', 'title', 'probability',
                      'automated_probability', 'lost_reason', 'create_uid', 'write_uid', 'create_date', 'write_date',
                      'reveal_id', 'dm_classification', 'dm_categorie', 'prod_etape', 'prod_categorie', 'prod_type',
                      'mail_texte', 'mail_civil', 'message_follower_ids', 'message_channel_ids', 'message_partner_ids',
                      'referred', 'partner_id', 'zip', 'color', 'date_open', 'date_conversion', 'date_deadline',
                      'activity_date_deadline', 'company_currency', 'message_is_follower', 'email_cc', 'user_email',
                      'email_normalized', 'is_automated_probability', 'activity_type_icon', 'user_login', 'day_close',
                      'day_open', 'lang_id', 'immo_data_coor_lat', 'immo_data_coor_long', 'immo_data_coor_type', 'id',
                      'partner_is_blacklisted', 'medium_id', 'my_activity_date_deadline', 'partner_name', 'notes',
                      'immo_data_street_num', 'phone_sanitized', 'message_needaction', 'country_id',
                      'message_main_attachment_id', 'immo_data_rooms', 'function', 'immo_data_firstname',
                      'priority', 'immo_data_rue', 'street', 'street2', 'activity_summary', 'immo_data_score',
                      'website', 'company_id', 'source_id', 'immo_data_street_suffix', 'immo_data_surface_hab',
                      'immo_data_surface_ter', 'title', 'prod_type', 'immo_data_type', 'phone_mobile_search',
                      'immo_data_valeur_basse', 'immo_data_valeur_haute', 'user_id', 'team_id', 'immo_data_ville',
                      'city', 'activity_date_deadline_my']

        for field in hide_list:

            if res.get(field):

                res[field]['searchable'] = False

        return res

    def prospects(self):
        self.ensure_one()
        prospects = self.env['crm.lead'].search([('type', '=', 'lead')])
        for prospect in prospects:
            if "leboncoin" in prospect.name:
                return
                

    @api.onchange('partner_id')
    def _compute_societe_nom(self):
        if self.partner_id.company_type == 'company':
            self.societe_nom = self.partner_id.name
            self.societe_phone = self.partner_id.phone
            self.societe_street = self.partner_id.street
            self.societe_street2 = self.partner_id.street2
            self.societe_city = self.partner_id.city
            self.societe_zip = self.partner_id.zip
            self.nom_ctct_ste = ""
            self.fct_ctct_ste = ""
            self.ste_website = self.partner_id.website

        elif self.partner_id.parent_id:
            self.societe_nom = self.partner_id.commercial_company_name
            self.societe_phone = self.partner_id.phone
            self.societe_street = self.partner_id.street
            self.societe_street2 = self.partner_id.street2
            self.societe_city = self.partner_id.city
            self.societe_zip = self.partner_id.zip
            self.nom_ctct_ste = self.partner_id.name
            self.fct_ctct_ste = self.partner_id.function
            self.ste_website = self.partner_id.website

        else:
            self.societe_nom = ""
            self.societe_phone = ""
            self.societe_street = ""
            self.societe_street2 = ""
            self.societe_city = ""
            self.societe_zip = ""
            self.nom_ctct_ste = ""
            self.fct_ctct_ste = ""
            self.ste_website = ""

    def action_update_salesperson(self):
        # self contient déjà les enregistrements sélectionnés
        # On filtre uniquement ceux avec immodata = True
        opportunities = self.filtered(lambda x: x.immodata)

        # Compteurs pour le rapport
        updated_count = 0
        skipped_count = 0

        for opp in opportunities:
            if opp.immo_data_codepostal:
                # Récupération du commercial en fonction du code postal
                new_salesperson = self.env['crm.sector'].get_salesperson_by_postal_code(
                    opp.immo_data_codepostal)
                if new_salesperson:
                    opp.write({
                        'user_id': new_salesperson.id
                    })
                    updated_count += 1
                else:
                    skipped_count += 1

            # Message de retour pour l'utilisateur
            message = f"{updated_count} opportunité(s) mise(s) à jour"
            if skipped_count:
                message += f", {skipped_count} ignorée(s) (pas de commercial trouvé)"
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Mise à jour des commerciaux',
                        'message': message,
                        'type': 'success',
                        'sticky': False,
                    }
                }

    @api.model
    def create_financement_lead(self, lead_id):
        """Crée une opportunité de financement à partir d'une opportunité existante"""
        print('create_financement_lead')
        lead = self.browse(lead_id)
        if not lead:
            #print('not lead')
            return False
            # Sauvegarder les valeurs originales
        original_user_id = lead.user_id.id
        original_team_id = lead.team_id.id
        original_stage_id = lead.stage_id.id
        original_date_last_stage_update = lead.date_last_stage_update

        # Récupération des paramètres de configuration
        company_financement_id = int(self.env['ir.config_parameter'].sudo().get_param(
            'company_financement', False))
        partner_id = int(self.env['ir.config_parameter'].sudo().get_param(
            'responsable_finance_user', False))
        print('partner_id', partner_id)
        if partner_id:
            user_obj = self.env['res.users'].search([('partner_id', '=', partner_id)], limit=1)
            responsable_finance_user_id = user_obj.id if user_obj else False
        else:
            responsable_finance_user_id = False

        team_finance_id = int(self.env['ir.config_parameter'].sudo().get_param(
            'team_finance', False))
        print('company_financement_id', company_financement_id, 'responsable_finance_user_id', responsable_finance_user_id, 'team_finance_id', team_finance_id)
        if not company_financement_id or not responsable_finance_user_id or not team_finance_id:
            return False


        # Conversion des IDs en objets
        company_financement = self.env['res.company'].browse(company_financement_id)
        responsable_finance = self.env['res.users'].browse(responsable_finance_user_id)
        team_finance = self.env['crm.team'].browse(team_finance_id)

        # Étape initiale pour la société de financement
        stage_id = self.env['crm.stage'].search([
            '|',
            ('company_id', '=', company_financement.id),
            ('company_id', '=', False)
        ], order='sequence', limit=1)

        # Création de l'opportunité de financement
        financement_vals = {
            'name': f"FINANCEMENT: {lead.name}",
            'partner_id': lead.partner_id.id,
            'contact_name': lead.contact_name,
            'immo_data_firstname': lead.immo_data_firstname,
            'mobile': lead.mobile,
            'mobile2': lead.mobile2,
            'email_from': lead.email_from,
            'phone': lead.phone,
            'reference_annonce': lead.reference_annonce,
            'source': lead.source,
            'description_annonce': lead.description_annonce,
            'ville_annonce': lead.ville_annonce,
            'price_annonce': lead.price_annonce,
            'company_id': company_financement.id,
            'user_id': responsable_finance.id,
            'team_id': team_finance.id,
            'origin_user_id': lead.user_id.id,
            'type': 'opportunity',
            'is_financement_lead': True,
            'stage_id': stage_id.id if stage_id else False,
            'description': f"""
                Opportunité de financement créée depuis:
                Référence: {lead.name}
                Client: {lead.partner_id.name if lead.partner_id else ''}
                Commercial d'origine: {lead.user_id.name if lead.user_id else ''}

                {lead.description or ''}
                """,
            'expected_revenue': lead.expected_revenue,
            'probability': lead.probability
        }
        print('financement_vals', financement_vals)
        # Création de la nouvelle opportunité
        #financement_lead = self.sudo().create(financement_vals)
        financement_lead = self.with_context(mail_auto_subscribe_no_notify=True, tracking_disable=True).sudo().create(
            financement_vals)
        print('**********************')
        print('financement_lead créé')
        print('**********************')
        print('financement_lead_id:',financement_lead.id,' user_id:',original_user_id,' team_id:',original_team_id,' lead_id:',lead.id)
        # Mise à jour de l'opportunité d'origine avec le lien vers l'opportunité de financement
        lead.write({
            'financement_lead_id': financement_lead.id,
            'financement_state': 'new',
            'user_id': original_user_id,
            'team_id': original_team_id,
            #'stage_id': original_stage_id,
            'date_last_stage_update': original_date_last_stage_update
        })
        print('financement_lead_id:', lead.financement_lead_id, ' user_id:', lead.user_id, ' team_id:', lead.team_id,
              ' lead_id:', lead.id)

        # Ajouter une note dans le chatter pour les deux opportunités
        body_original = _(
            f"<p>Opportunité de financement créée: <a href='#' data-oe-model='crm.lead' data-oe-id='{financement_lead.id}'>{financement_lead.name}</a></p>")
        body_finance = _(
            f"<p>Créée depuis l'opportunité: <a href='#' data-oe-model='crm.lead' data-oe-id='{lead.id}'>{lead.name}</a></p>")

        lead.message_post(body=body_original)
        financement_lead.message_post(body=body_finance)
        lead.write({
            'date_last_stage_update': original_date_last_stage_update
        })
        return financement_lead.id

    @api.model
    def get_empty_list_help(self, help):
        """Surcharge pour afficher l'email de l'équipe de la société courante"""
        import logging
        _logger = logging.getLogger(__name__)

        _logger.info("get_empty_list_help appelée - context: %s", self._context)

        help_title, sub_title = "", ""

        if self._context.get('default_type') == 'lead':
            help_title = _('Créez une piste pour commencer')
        else:
            help_title = _('Créez une opportunité pour commencer à utiliser votre pipeline.')

        # Récupérer la société courante DEPUIS LE CONTEXTE
        allowed_company_ids = self._context.get('allowed_company_ids')
        if allowed_company_ids and len(allowed_company_ids) > 0:
            current_company_id = allowed_company_ids[0]
            company = self.env['res.company'].browse(current_company_id)
        else:
            company = self.env.company

        _logger.info("Société courante: %s (ID=%s)", company.name, company.id)

        # Récupérer l'équipe
        team = None
        alias_record = None

        # 1. Essayer de récupérer l'équipe du contexte
        team_id = self._context.get('default_team_id')

        if team_id:
            team = self.env['crm.team'].browse(team_id)
            if team.company_id == company:
                _logger.info("Équipe trouvée via contexte: %s", team.name)
            else:
                team = None
                _logger.info("Équipe du contexte ne correspond pas à la société courante")

        # 2. Si pas d'équipe dans le contexte, chercher une équipe de la société courante
        if not team:
            user = self.env.user

            # Chercher l'équipe de l'utilisateur qui appartient à cette société
            if user.sale_team_id and user.sale_team_id.company_id.id == company.id:
                team = user.sale_team_id
                _logger.info("Équipe trouvée via l'utilisateur: %s", team.name)
            else:
                # Chercher une équipe CRM de cette société dont l'utilisateur est membre
                team = self.env['crm.team'].search([
                    ('member_ids', 'in', user.id),
                    '|',
                    ('company_id', '=', company.id),
                    ('company_id', '=', False)
                ], limit=1)

                if team:
                    _logger.info("Équipe trouvée via membre: %s (company=%s)",
                                 team.name, team.company_id.name if team.company_id else 'Toutes')
                else:
                    # Si toujours rien, prendre n'importe quelle équipe de cette société
                    team = self.env['crm.team'].search([
                        '|',
                        ('company_id', '=', company.id),
                        ('company_id', '=', False)
                    ], order='id asc', limit=1)
                    _logger.info("Équipe trouvée via société: %s", team.name if team else 'None')

        # 3. Récupérer l'alias de l'équipe trouvée
        if team and team.alias_id and team.alias_id.alias_name and team.alias_id.alias_domain:
            alias_record = team.alias_id
            _logger.info("Alias trouvé pour l'équipe %s: %s@%s",
                         team.name, alias_record.alias_name, alias_record.alias_domain)

        # 4. Si pas d'alias trouvé, utiliser le comportement par défaut
        if not alias_record:
            _logger.info("Pas d'alias pour l'équipe, recherche d'un alias par défaut")
            alias_record = self.env['mail.alias'].search([
                ('alias_name', '!=', False),
                ('alias_name', '!=', ''),
                ('alias_model_id.model', '=', 'crm.lead'),
                ('alias_parent_model_id.model', '=', 'crm.team'),
                ('alias_force_thread_id', '=', False)
            ], limit=1)
            if alias_record:
                _logger.info("Alias par défaut trouvé: %s@%s",
                             alias_record.alias_name, alias_record.alias_domain)

        if alias_record and alias_record.alias_domain and alias_record.alias_name:
            email = '%s@%s' % (alias_record.alias_name, alias_record.alias_domain)
            email_link = "<b><a href='mailto:%s'>%s</a></b>" % (email, email)
            sub_title = _(
                'Utilisez le bouton <i>Créer</i> en haut à gauche, ou envoyez un email à %s pour tester la passerelle de messagerie.') % (
                            email_link)
        else:
            _logger.warning("Aucun alias trouvé")
            sub_title = _('Utilisez le bouton <i>Créer</i> en haut à gauche.')

        return '<p class="o_view_nocontent_smiling_face">%s</p><p class="oe_view_nocontent_alias">%s</p>' % (help_title,
                                                                                                             sub_title)