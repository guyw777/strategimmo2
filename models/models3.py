# -*- coding: utf-8 -*-

from flectra import models, fields, api, _
from datetime import datetime, timedelta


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

class strategimmo_crm_lead(models.Model):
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
    maj_par = fields.Char(string="Modifie par (Apimo)")
    date_maj = fields.Date(string="Date de modification Apimo")
    date_maj_an = fields.Boolean(string="Modifié moins d'un an", compute="_compute_date_maj_an", store=True)
    #contacts_count = fields.Integer(string="Nombre de contacts", compute='_compute_contacts_count', store=True )
    financement = fields.Boolean(string="Financement", default=False)
    collab_reference = fields.Boolean(string="Le Collaborateur vient de la référence", default=True)

    #@api.depends('email_from')
    #def _compute_contacts_count(self):
    #    for record in self:
    #        if record.email_from:
    #            record.contacts_count = self.search_count([('email_from', '=', record.email_from)])
    #        else:
    #            record.contacts_count = 0

    @api.depends('date_cree')
    def _compute_date_cree_an(self):
        for record in self:
            if record.date_cree:
                record.date_cree_an = (datetime.now().date() - record.date_cree).days < 365
            else:
                record.date_cree_an = False

    @api.depends('date_maj')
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
        #           self.is_company = self.partner_id.is_company
            #else self.societe_nom = ""


  #  def _compute_is_company(self):
   #     if self.partner_id.is_company
    #        self.is_company = self.partner_id.is_company

 #      else:


#       if self.partner_id:
  #          for lead in self:
    #            lead.societe_nom = "test"
                    #self.env['res.partner'].name
#            partner = self.env['res.partner'].search_read([('self.customer_number', 'ilike', 'self.phone')])
#            self.customer_id = partner
#            return self.customer_id



#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
