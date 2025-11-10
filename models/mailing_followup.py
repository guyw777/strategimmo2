# -*- coding: utf-8 -*-
# Part of Odoo, Flectra. See LICENSE file for full copyright and licensing details.

from flectra import api, fields, models, _


class MassMailing(models.Model):
    _inherit = 'mailing.mailing'

    parent_mailing_id = fields.Many2one('mailing.mailing', string='Parent Mailing', ondelete='cascade')
    child_mailing_ids = fields.One2many('mailing.mailing', 'parent_mailing_id', string='Follow-up Mailings')
    child_mailing_count = fields.Integer('Follow-up Count', compute='_compute_child_mailing_count')

    @api.depends('child_mailing_ids')
    def _compute_child_mailing_count(self):
        for mailing in self:
            mailing.child_mailing_count = len(mailing.child_mailing_ids)

    def action_view_followup_mailings(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("mass_mailing.mailing_mailing_action_mail")
        action['name'] = _('Mailings de Suivi pour %s') % self.subject
        action['domain'] = [('parent_mailing_id', '=', self.id)]
        action['context'] = {
            'default_parent_mailing_id': self.id,
            'search_default_parent_mailing_id': self.id,
        }
        return action

    def action_create_followup_mailing(self):
        self.ensure_one()

        # Vérifier s'il y a des destinataires éligibles
        target_traces = self.mailing_trace_ids.filtered(
            lambda t: t.opened and not t.clicked and t.email
        )

        if not target_traces:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Aucun destinataire éligible'),
                    'message': _('Aucun destinataire n\'a ouvert sans cliquer dans ce mailing.'),
                    'type': 'warning',
                }
            }

        # Ouvrir le wizard
        return {
            'type': 'ir.actions.act_window',
            'name': _('Créer un Mailing de Suivi'),
            'res_model': 'mailing.mailing.followup',
            'view_mode': 'form',
            'target': 'new',
            'context': {'active_id': self.id},
        }

    def get_opened_not_clicked_count(self):
        """Retourne le nombre de destinataires qui ont ouvert mais pas cliqué"""
        self.ensure_one()
        return len(self.mailing_trace_ids.filtered(lambda t: t.opened and not t.clicked))

    def get_opened_not_clicked_traces(self):
        """Retourne les traces des destinataires qui ont ouvert mais pas cliqué"""
        self.ensure_one()
        return self.mailing_trace_ids.filtered(lambda t: t.opened and not t.clicked)