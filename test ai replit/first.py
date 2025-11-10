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

    def create_opportunity(self, email):
        """
        Creates a new opportunity based on the parsed email data.
        """
        # Check if the sender is allowed
        if not self.is_sender_allowed(email.sender):
            raise UserError(_("Sender not allowed: %s" % email.sender))

        # Extract structured information from the email
        data = self.parse_email(email)

        # Create a new opportunity
        opportunity = self.env['crm.lead'].create({
            'name': data.get('field1'),
            # Add other fields based on the parsed data
            'partner_id': self.find_partner(data.get('field2')),
            # Add other fields as needed
        })

        # Update the opportunity with the parsed data
        opportunity.write({
            # Update fields with the extracted data
            'description': data.get('field3'),
            # Update other fields as needed
        })

        # Send a confirmation email to the opportunity's prospect
        self.send_confirmation_email(opportunity)

        return opportunity

    def find_partner(self, partner_name):
        """
        Finds the partner based on the partner name.
        """
        partner = self.env['res.partner'].search([('name', '=', partner_name)], limit=1)
        if not partner:
            raise UserError(_("Partner not found: %s" % partner_name))
        return partner.id

    def is_sender_allowed(self, sender):
        """
        Checks if the sender is allowed to create opportunities.
        """
        # Implement your sender validation logic here
        # For example, check if the sender is in a specific list or domain
        return True

    def send_confirmation_email(self, opportunity):
        """
        Sends a confirmation email to the opportunity's prospect.
        """
        # Create the email template
        template = self.env.ref('your_module.email_template_opportunity_confirmation')

        # Send the email
        mail_mail = MailMail.create({
            'email_from': template.email_from,
            'email_to': opportunity.partner_id.email,
            'subject': template.subject,
            'body_html': template.body_html,
            'model': 'crm.lead',
            'res_id': opportunity.id,
        })
        mail_mail.send()