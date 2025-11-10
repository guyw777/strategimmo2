# -*- coding: utf-8 -*-
# Part of Odoo, Flectra. See LICENSE file for full copyright and licensing details.

from flectra import api, fields, models, _
from flectra.exceptions import UserError


class MassMailingFollowup(models.TransientModel):
    _name = 'mailing.mailing.followup'
    _description = 'Mailing Followup Wizard'

    parent_mailing_id = fields.Many2one('mailing.mailing', string='Parent Mailing', required=True, ondelete='cascade')
    subject = fields.Char('Subject', required=True)
    body_html = fields.Html('Body', sanitize_attributes=False)
    recipient_count = fields.Integer('Recipients Count', compute='_compute_recipient_count')

    @api.depends('parent_mailing_id')
    def _compute_recipient_count(self):
        for record in self:
            if record.parent_mailing_id:
                # Compter les destinataires qui ont ouvert mais pas cliqué
                opened_traces = record.parent_mailing_id.mailing_trace_ids.filtered(
                    lambda t: t.opened and not t.clicked and t.email
                )
                record.recipient_count = len(opened_traces)
            else:
                record.recipient_count = 0

    @api.model
    def default_get(self, fields):
        res = super(MassMailingFollowup, self).default_get(fields)
        if 'parent_mailing_id' in fields and self._context.get('active_id'):
            res['parent_mailing_id'] = self._context.get('active_id')
        if 'subject' in fields and res.get('parent_mailing_id'):
            parent_mailing = self.env['mailing.mailing'].browse(res['parent_mailing_id'])
            res['subject'] = _('Suivi: %s') % parent_mailing.subject
        return res

    def action_create_followup_mailing(self):
        self.ensure_one()
        parent_mailing = self.parent_mailing_id

        # Récupérer les traces qui ont ouvert mais pas cliqué
        target_traces = parent_mailing.mailing_trace_ids.filtered(
            lambda t: t.opened and not t.clicked and t.email
        )

        if not target_traces:
            raise UserError(_('Aucun destinataire trouvé qui a ouvert mais n\'a pas cliqué sur l\'email.'))

        # Préparer le domaine selon le modèle
        if parent_mailing.mailing_model_name == 'mailing.list':
            # Pour les listes de mailing, filtrer par email normalisé
            target_emails = [t.email for t in target_traces if t.email]
            # Normaliser les emails pour la recherche
            normalized_emails = []
            for email in target_emails:
                normalized = self.env['mail.thread']._email_normalize(email)
                if normalized:
                    normalized_emails.append(normalized)

            if not normalized_emails:
                raise UserError(_('Aucune adresse email valide trouvée.'))

            mailing_domain = [('email_normalized', 'in', normalized_emails)]

        else:
            # Pour les autres modèles, filtrer par res_id
            target_res_ids = [t.res_id for t in target_traces if t.res_id]
            if not target_res_ids:
                raise UserError(_('Aucun enregistrement cible trouvé.'))

            mailing_domain = [('id', 'in', target_res_ids)]

        # Créer le nouveau mailing
        followup_mailing = self.env['mailing.mailing'].create({
            'subject': self.subject,
            'body_html': self.body_html,
            'email_from': parent_mailing.email_from,
            'reply_to': parent_mailing.reply_to,
            'reply_to_mode': parent_mailing.reply_to_mode,
            'mailing_model_id': parent_mailing.mailing_model_id.id,
            'mailing_model_real': parent_mailing.mailing_model_real,
            'mailing_model_name': parent_mailing.mailing_model_name,
            'mailing_domain': repr(mailing_domain),
            'campaign_id': parent_mailing.campaign_id.id if parent_mailing.campaign_id else False,
            'user_id': parent_mailing.user_id.id,
            'attachment_ids': [(6, 0, parent_mailing.attachment_ids.ids)],
            'parent_mailing_id': parent_mailing.id,
            'mailing_type': parent_mailing.mailing_type,
            'contact_list_ids': [(6, 0,
                                  parent_mailing.contact_list_ids.ids)] if parent_mailing.mailing_model_name == 'mailing.list' else [
                (5,)],
        })

        # Rediriger vers le nouveau mailing
        return {
            'type': 'ir.actions.act_window',
            'name': _('Mailing de Suivi'),
            'res_model': 'mailing.mailing',
            'res_id': followup_mailing.id,
            'view_mode': 'form',
            'target': 'current',
        }