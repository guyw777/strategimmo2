from flectra import models, fields, api, _
from flectra.exceptions import UserError
from flectra.addons.mail.models.mail_mail import MailMail
from flectra.addons.mail.models.mail_message import Message
import re
import unicodedata

from bs4 import BeautifulSoup

class EmailParser(models.Model):
    _name = 'email.parser'
    _description = 'Email Parser for Opportunities'




    def parse_email(self, email_html):
        """
        Parses the email content and extracts structured information.
        """
        try:
            parsed_data = {}

            # Use regular expressions to extract data
            prenom_match = re.search(r"<span style=\"color:#8191a0\">Prénom : </span><strong>(.*?)</strong>",
                                     email_html)
            nom_match = re.search(r"<span style=\"color:#8191a0\">Nom : </span><strong>(.*?)</strong>", email_html)
            email_match = re.search(r"<span style=\"color:#8191a0\">E-mail : </span><strong>(.*?)</strong>", email_html)
            telephone_match = re.search(r"<span style=\"color:#8191a0\">Téléphone : </span><strong>(.*?)</strong>",
                                        email_html)
            ville_match = re.search(r"<span style=\"color:#8191a0\">Ville : </span><strong>(.*?)</strong>", email_html)
            details_match = re.search(r"<b>(.*?)</b><br>", email_html)  # Improved details extraction
            prix_match = re.search(r"<b><span style=\"color:#1a1a1a\">(.*?)</span></b>",
                                   email_html)  # Improved price extraction with span and style
            if prix_match:  # Check if a match was found first
                prix = prix_match.group(1)  # Extract the matched string
                # print(prix.type())
                parsed_data["Prix"] = prix.replace("\xa0", " ").strip()
            else:
                parsed_data["Prix"] = None
            reference_match = re.search(r"<span style=\"color:#8191a0\">Référence : </span>(.*?)</p>",
                                        email_html)  # FIX: Capture until </p>
            lien_match = re.search(r"<span style=\"color:#8191a0\">Lien : </span><a href=\"(.*?)\">", email_html)

            parsed_data["Prénom"] = prenom_match.group(1).strip() if prenom_match else None
            parsed_data["Nom"] = nom_match.group(1).strip() if nom_match else None
            parsed_data["E-mail"] = email_match.group(1).strip() if email_match else None
            parsed_data["Téléphone"] = telephone_match.group(1).strip() if telephone_match else None
            parsed_data["Ville"] = ville_match.group(1).strip() if ville_match else None
            parsed_data["Détails"] = details_match.group(1).strip() if details_match else None
            # parsed_data["Prix"] = prix_match.group(1).strip() if prix_match else None # Extract price
            parsed_data["Référence"] = reference_match.group(1).strip() if reference_match else None
            parsed_data["Lien"] = lien_match.group(1).strip() if lien_match else None
            print('parsed_data:')
            print(parsed_data)
            return parsed_data

        except Exception as e:
            print(f"Error parsing email: {e}")  # Handle exceptions gracefully
            return None



    def get_portal_url(self, opportunity):
        """
        Generates the portal URL with pre-populated data.
        """
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        portal_url = f"{base_url}/web#id={opportunity.id}&view_type=form&model=crm.lead&menu_id=false&action=28"  # Replace 429 with your form's action ID
        return portal_url

    def send_confirmation_email(self, lead):
        """
        Sends a confirmation email to the lead's prospect.
        """

        # get TEMPLATE confirmation fiche le boncoin
        template = self.env['mail.template'].search(
            [('name', '=', 'Confirmation fiche leboncoin')]
        )
        if template:
            template = template[0]
            # Generate the portal URL
            portal_url = self.get_portal_url(lead)
            # Render the template with the opportunity data
            rendered_body_html = template.with_context(
                lead=lead,
                portal_url=portal_url
            ).render(template.body_html)

            # Send the email
            mail_mail = MailMail.create({
                'email_from': template.email_from,
                'email_to': lead.partner_id.email,
                'subject': template.subject,
                'body_html': template.body_html.replace('[portal_url]', portal_url),
                'model': 'crm.lead',
                'res_id': lead.id,
            })
            mail_mail.send()
        else:
            raise UserError(f"Le Template dont le nom est 'Confirmation fiche leboncoin' n'a pas été trouvé'.")

class MessageOverride(models.Model):
    _inherit = 'mail.message'
    def create(self, vals_list):
        """Overrides the create method to handle email parsing"""
        messages = []
        for vals in vals_list:
            if vals.get('subject') and ' sur leboncoin' in vals.get('subject') and vals.get('model') == 'crm.lead':
                message = super(MessageOverride, self).create(vals)
                print('message intercepted')
                # Parse the email content
                data = self.env['email.parser'].parse_email(message['body'])  # Call the parsing function
                # Update the lead with the parsed data
                lead = self.env['crm.lead'].browse(vals['res_id'])
                lead.write({
                    'immo_data_firstname': data['Prénom'],
                    'contact_name': data['Nom'],
                    'email_from': data['E-mail'],
                    'phone': data['Téléphone'],
                    'ville_leboncoin': data['Ville'],
                    'url_leboncoin': data['Lien'],
                    'reference_leboncoin': data['Référence'],
                    'description_leboncoin': data['Détails'],
                    'price_leboncoin': data['Prix'],
                })
                # Send confirmation email
                print('send email confirmation')
                #self.env['email.parser'].send_confirmation_email(lead)
            else:
                print('message NOT intercepted')
                message = super(MessageOverride, self).create(vals)
            messages.append(message)
        # Process messages after creation (for sudo)
        for message in messages:
            msg_sudo = message.sudo()

        return messages

class CrmLead(models.Model):
    _inherit = 'crm.lead'
    reference_leboncoin = fields.Char("Référence")
    url_leboncoin = fields.Char("Url")
    ville_leboncoin = fields.Char("Ville")
    description_leboncoin = fields.Char("Description")
    price_leboncoin = fields.Char("Price")



