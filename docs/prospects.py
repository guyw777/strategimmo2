from flectra import models, fields, api, _
from flectra.exceptions import UserError
from flectra.addons.mail.models.mail_mail import MailMail
from flectra.addons.mail.models.mail_message import Message
import re
import unicodedata

from bs4 import BeautifulSoup

class MailMessage(models.Model):
    _inherit = 'mail.message'


    @api.model_create_multi
    def create(self, vals_list):
        messages = super(MailMessage, self).create(vals_list)  # Call the original create method first
        print('vals_list: ', vals_list)
        for message in messages.filtered(lambda m: " sur leboncoin" in m.subject):  # Use filtered() for efficiency
            print('message intercepted')
            lead = self.env['crm.lead'].search([('id', '=', message.res_id)], limit=1)


            if lead:
                parsed_info = self.email_parser(message.body)  # Pass message.body
                print('Message body:')
                print(message.body)

                if parsed_info:

                    # Map parsed info to lead fields.  Adapt these mappings as needed based on your lead fields.

                    lead.write({
                        'contact_name': parsed_info.get('Nom'),
                        'immo_data_firstname': parsed_info.get('Prénom'),
                        'email_from': parsed_info.get('E-mail'),  # Or 'email_work' or other appropriate field
                        'mobile': parsed_info.get('Téléphone'),
                        'ville_leboncoin': parsed_info.get('Ville'),
                        'description_leboncoin': parsed_info.get('Détails'),
                        'price_leboncoin': parsed_info.get('Prix'),
                        'url_leboncoin': parsed_info.get('Lien'),
                        'reference_leboncoin': parsed_info.get('Référence'),
                        'type' : "opportunity",
                        # ... Add other mappings for Prix, Référence, Lien, etc. ...
                    })

                else:
                    _logger.warning(f"Failed to parse Le Bon Coin email (message ID: {message.id})") # Use _logger

        return messages




    def email_parser(self, email_html):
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

    def send_email(self, subject, body_html, email_from, email_to):
        # Prepare the email values
        email_values = {
            'subject': subject,
            'body_html': body_html,  # Use 'body_html' for HTML content
            'email_from': email_from,
            'email_to': email_to,
        }

        # Create the email record
        mail_id = self.env['mail.mail'].create(email_values)

        # Send the email
        mail_id.send()


class CrmLead(models.Model):
    _inherit = 'crm.lead'
    reference_leboncoin = fields.Char("Référence")
    url_leboncoin = fields.Char("Url")
    ville_leboncoin = fields.Char("Ville")
    description_leboncoin = fields.Char("Description")
    price_leboncoin = fields.Char("Price")
    # Champ pour stocker le token unique pour le formulaire
    access_token = fields.Char('Token pour accès', compute='_compute_access_token')

    def _compute_access_token(self):
        for lead in self:
            lead.access_token = lead._generate_access_token()  # Voir la fonction ci-dessous

    def _generate_access_token(self):
        # Générer un token unique.  Utiliser secrets.token_urlsafe() est recommandé
        import secrets
        return secrets.token_urlsafe(32)

    def send_update_information_email(self):
        for lead in self:
            base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')
            update_url = f"{base_url}/my_module/update_lead/{lead.access_token}"

            template_id = self.env.ref('my_module.email_template_update_lead').id  # Assurez-vous d'avoir créé ce template
            template = self.env['mail.template'].browse(template_id)

            template_values = {
                'lead': lead,
                'update_url': update_url,
            }
            template.send_mail(lead.id, force_send=True, email_values=template_values)



