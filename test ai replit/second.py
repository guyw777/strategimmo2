from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.addons.mail.models.mail_mail import MailMail

class EmailParser(models.Model):
    _name = 'email.parser'
    _description = 'Email Parser for Opportunities'

    def parse_email(self, email):
        """
        Parses the email content and extracts structured information.
        """
        data = {}
        for line in email.body_html.splitlines():
            parts = line.split(':', 1)
            if len(parts) == 2:
                data[parts[0].strip()] = parts[1].strip()
        return data

    def handle_lead_creation(self, lead):
        """
        Handles the creation of a new lead.
        """
        if 'your_specific_string' in lead.name:
            # Check if the lead has an email attachment
            if lead.message_ids:
                # Get the first email attachment
                email = lead.message_ids[0]
                # Parse the email content
                data = self.parse_email(email)
                # Update the lead with the parsed data
                lead.write({
                    'phone': data.get('Phone'),
                    'name': data.get('Name'),
                    'city': data.get('City'),
                })
                # Send confirmation email
                self.send_confirmation_email(lead)

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    def create(self, vals):
        """
        Overrides the create method to handle email parsing.
        """
        lead = super(CrmLead, self).create(vals)
        # Call the email parser function to handle lead creation
        self.env['email.parser'].handle_lead_creation(lead)
        return lead

    def send_confirmation_email(self, lead):
        """
        Sends a confirmation email to the lead's prospect.
        """
        # Create the email template
        template = self.env.ref('your_module.email_template_opportunity_confirmation')

        # Send the email
        mail_mail = MailMail.create({
            'email_from': template.email_from,
            'email_to': lead.partner_id.email,
            'subject': template.subject,
            'body_html': template.body_html,
            'model': 'crm.lead',
            'res_id': lead.id,
        })
        mail_mail.send()