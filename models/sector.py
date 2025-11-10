# -*- coding: utf-8 -*-
# models/sector.py
from flectra import models, fields, api, _
from flectra.exceptions import ValidationError


class PostalCode(models.Model):
    _name = 'crm.postal.code'
    _description = 'Code Postal'

    name = fields.Char(string='Code Postal', required=True)
    city = fields.Char(string='Localité', required=False)
    sector_id = fields.Many2one('crm.sector', string='Secteur')

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            # Recherche si le code postal existe déjà
            existing_code = self.search([
                ('name', '=', self.name),
                ('id', '!=', self._origin.id)  # Exclure l'enregistrement actuel en cas de modification
            ])
            if existing_code:
                # Si le code existe, on vide le champ et on affiche un warning
                self.name = False
                return {
                    'warning': {
                        'title': 'Code postal déjà utilisé',
                        'message': f'Le code postal {existing_code[0].name} est déjà attribué au secteur {existing_code[0].sector_id.name}'
                    }
                }


class SectorTeamMember(models.Model):
    _name = 'crm.sector.team.member'
    _description = 'Membre d\'équipe de secteur'

    user_id = fields.Many2one('res.users', string='Utilisateur',
                              domain=[('share', '=', False), ('en_fonction', '=', True)], required=True)
    sector_id = fields.Many2one('crm.sector', string='Secteur', required=True)

    _sql_constraints = [
        ('unique_user_sector', 'unique(user_id, sector_id)',
         'Cet utilisateur est déjà membre de cette équipe de secteur!')
    ]


class Sector(models.Model):
    _name = 'crm.sector'
    _description = 'Secteur Commercial'

    name = fields.Char(string='Nom du Secteur', required=True)
    # Le commercial devient le responsable de secteur
    salesperson_id = fields.Many2one('res.users', string='Responsable de Secteur',
                                     domain=[('share', '=', False), ('en_fonction', '=', True)], required=False)
    postal_code_ids = fields.One2many('crm.postal.code', 'sector_id', string='Codes Postaux')
    # Ajout des membres d'équipe de secteur
    team_member_ids = fields.One2many('crm.sector.team.member', 'sector_id', string='Membres de l\'équipe')

    @api.model
    def get_salesperson_by_postal_code(self, postal_code):
        """Retourne l'ID du commercial associé à un code postal.
        par exemple: vendeur_id = self.env['crm.sector'].get_salesperson_by_postal_code(immo_data_codepostal_val) """
        postal_code_rec = self.env['crm.postal.code'].search([('name', '=', postal_code)], limit=1)
        if postal_code_rec and postal_code_rec.sector_id:
            return postal_code_rec.sector_id.salesperson_id.id
        return False

    @api.model
    def get_salesperson_by_city(self, city):
        """Retourne l'ID du commercial associé à une localité."""
        postal_code_rec = self.env['crm.postal.code'].search([('city', 'ilike', city)], limit=1)
        if postal_code_rec and postal_code_rec.sector_id:
            return postal_code_rec.sector_id.salesperson_id.id
        return False

    def get_sector_by_postal_code(self, postal_code):
        """Retourne l'ID du secteur associé à un code postal."""
        postal_code_rec = self.env['crm.postal.code'].search([('name', '=', postal_code)], limit=1)
        if postal_code_rec and postal_code_rec.sector_id:
            return postal_code_rec.sector_id.id
        return False

    @api.model
    def assign_lead_by_sector_with_team_check(self, lead_id, postal_code=None, city=None):
        """
        Attribue un commercial à la fiche CRM en tenant compte de l'équipe du secteur.
        Si le commercial actuel est membre de l'équipe du secteur, on le conserve.
        Sinon, on attribue le responsable du secteur.
        exemple:
        vendeur_id = self.env['crm.sector'].assign_lead_by_sector_with_team_check(lead_id, postal_code=None, city=None)
        """
        lead = self.env['crm.lead'].browse(lead_id)

        # Si un code postal a été fourni, on l'utilise pour trouver le secteur
        if postal_code:
            sector_id = self.get_sector_by_postal_code(postal_code)
        # Sinon, on utilise la ville si disponible
        elif city:
            postal_code_rec = self.env['crm.postal.code'].search([('city', 'ilike', city)], limit=1)
            sector_id = postal_code_rec.sector_id.id if postal_code_rec else False
        # Si pas de code postal ni de ville fourni, on utilise ceux de la fiche CRM
        else:
            postal_code = lead.zip
            sector_id = self.get_sector_by_postal_code(postal_code) if postal_code else False

            # Si on n'a pas trouvé de secteur avec le code postal, on essaie avec la ville
            if not sector_id and lead.city:
                postal_code_rec = self.env['crm.postal.code'].search([('city', 'ilike', lead.city)], limit=1)
                sector_id = postal_code_rec.sector_id.id if postal_code_rec else False

        # Si on a trouvé un secteur
        if sector_id:
            sector = self.browse(sector_id)
            current_user_id = lead.user_id.id if lead.user_id else False

            # Vérifier si le commercial actuel est membre de l'équipe du secteur
            is_team_member = self.env['crm.sector.team.member'].search_count([
                ('sector_id', '=', sector_id),
                ('user_id', '=', current_user_id)
            ]) > 0

            # Si le commercial actuel est un membre de l'équipe, on le conserve
            if is_team_member:
                return current_user_id
            # Sinon, on assigne le responsable du secteur
            else:
                return sector.salesperson_id.id

        return False

    @api.model
    def assign_lead_by_sector_with_team_check2(self, user_id=None, postal_code=None, city=None):
        """
        Attribue un commercial à la fiche CRM en tenant compte de l'équipe du secteur.
        Si le commercial actuel est membre de l'équipe du secteur, on le conserve.
        Sinon, on attribue le responsable du secteur.
        exemple:
        vendeur_id = self.env['crm.sector'].assign_lead_by_sector_with_team_check(immo_data_codepostal_val)
        """
        sector_id = None
        # Si un code postal a été fourni, on l'utilise pour trouver le secteur
        if postal_code:
            sector_id = self.get_sector_by_postal_code(postal_code)
        # Sinon, on utilise la ville si disponible
        elif city:
            postal_code_rec = self.env['crm.postal.code'].search([('city', 'ilike', city)], limit=1)
            sector_id = postal_code_rec.sector_id.id if postal_code_rec else False
        # Si pas de code postal ni de ville fourni, on utilise ceux de la fiche CRM


        # Si on a trouvé un secteur
        if sector_id:
            sector = self.browse(sector_id)
            current_user_id = user_id.id if user_id else False

            # Vérifier si le commercial actuel est membre de l'équipe du secteur
            is_team_member = self.env['crm.sector.team.member'].search_count([
                ('sector_id', '=', sector_id),
                ('user_id', '=', current_user_id)
            ]) > 0

            # Si le commercial actuel est un membre de l'équipe, on le conserve
            if is_team_member:
                return current_user_id
            # Sinon, on assigne le responsable du secteur
            else:
                return sector.salesperson_id.id

        return False