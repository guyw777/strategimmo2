from flectra import models, fields, api
from flectra.osv import expression

class CrmLeadSource2Emails(models.Model):
    _name = 'crm.lead.source2.emails'
    _description = 'ImmoData Emails for CRM Leads'

    email = fields.Char(
        string='Email',
        required=True,
        index=True,
        help="Adresse électronique de immodata"
    )
    date_added = fields.Datetime(
        string='Date Added',
        default=fields.Datetime.now,
        required=True,
        help="Date à laquelle ce courriel a été ajouté à partir de immodata"
    )

    _sql_constraints = [
        ('unique_email',
         'unique(email)',
         'Cet email est déjà enregistré dans immodata!')
    ]

class MailingMailing(models.Model):
    _inherit = 'mailing.mailing'

    exclude_source2 = fields.Boolean(
        string='Exclude Immodata contacts',
        default=True,
        help="Si cette case est cochée, les contacts dont l'adresse électronique existe dans la liste Immodata seront exclus de l'envoi."
    )

    def _get_recipients_domain(self):
        domain = super()._get_recipients_domain()
        if self.exclude_source2:
            source2_emails = self.env['crm.lead.source2.emails'].search([]).mapped('email')
            if source2_emails:
                domain = expression.AND([
                    domain,
                    [('email_from', 'not in', source2_emails)]
                ])
        return domain

# Exemple de fonction à utiliser dans votre webhook
def add_email_to_source2(self, email):
    """
    Ajoute un email à la table des emails source2.
    Vérifie d'abord si l'email existe déjà pour éviter les erreurs de contrainte unique.
    """
    if not email:
        return
        
    # Vérifier si l'email existe déjà avant de l'ajouter
    existing = self.env['crm.lead.source2.emails'].search_count([('email', '=', email)])
    if not existing:
        self.env['crm.lead.source2.emails'].create({
            'email': email
        })