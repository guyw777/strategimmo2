# -*- coding: utf-8 -*-

# models/sector.py
from flectra import models, fields, api, _
from flectra.exceptions import ValidationError

# -*- coding: utf-8 -*-

# models/sector.py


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


class Sector(models.Model):
    _name = 'crm.sector'
    _description = 'Secteur Commercial'

    name = fields.Char(string='Nom du Secteur', required=True)
    salesperson_id = fields.Many2one('res.users', string='Commercial',
                                     domain=[('share', '=', False), ('en_fonction', '=', True)], required=False)
    postal_code_ids = fields.One2many('crm.postal.code', 'sector_id', string='Codes Postaux')

    @api.model
    def get_salesperson_by_postal_code(self, postal_code):
        """Retourne l'ID du commercial associé à un code postal."""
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