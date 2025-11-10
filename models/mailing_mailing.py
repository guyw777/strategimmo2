# Dans models/mailing_mailing.py# -*- coding: utf-8 -*-
from flectra import api, fields, models, tools

class MassMailing(models.Model):
    _inherit = 'mailing.mailing'

    def action_send_mail(self, res_ids=None):
        """Remet maj_lead à False pour les leads concernés avant l'envoi du mailing"""
        # Traiter chaque mailing individuellement
        for mailing in self:
            # Vérifier si le mailing cible le modèle crm.lead
            if mailing.mailing_model_real == 'crm.lead':
                # Obtenir les IDs des leads qui vont recevoir le mailing
                if res_ids is None:
                    target_res_ids = mailing._get_remaining_recipients()
                else:
                    target_res_ids = res_ids

                if target_res_ids:
                    # Remettre maj_lead à False pour tous les leads ciblés
                    # sans déclencher de notification ni de message dans le chatter
                    self.env['crm.lead'].browse(target_res_ids).with_context(
                        mail_notrack=True,
                        mail_create_nolog=True
                    ).write({'maj_lead': False})

        # Appeler la méthode parent pour continuer l'envoi
        return super(MassMailing, self).action_send_mail(res_ids=res_ids)