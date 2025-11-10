# -*- coding: utf-8 -*-
from flectra import http
from flectra.http import Controller, route, request
from flectra import models, fields, api, _


# class Strategimmo(http.Controller):
#     @http.route('/strategimmo/strategimmo/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/strategimmo/strategimmo/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('strategimmo.listing', {
#             'root': '/strategimmo/strategimmo',
#             'objects': http.request.env['strategimmo.strategimmo'].search([]),
#         })

#     @http.route('/strategimmo/strategimmo/objects/<model("strategimmo.strategimmo"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('strategimmo.object', {
#             'object': obj
#         })
class MyModuleController(http.Controller):
    # _name = 'strategimmo2.controller'
    # _description = 'Strategimmo2 Controller'

    @http.route(['/strategimmo2/update_lead/<string:token>'], type='http', auth='public', website=True, sitemap=False)
    def update_lead(self, token, **kw):
        lead = request.env['crm.lead'].sudo().search([('access_token', '=', token)], limit=1)

        if not lead:
            return "Token invalide ou expiré."

        if request.httprequest.method == 'POST':
            try:
                # Récupération des données du formulaire
                motif_achat = request.httprequest.form.get('motif_achat')
                zip_vente = request.httprequest.form.get('zip_vente')
                est_vendeur = request.httprequest.form.get('est_vendeur') == 'true'
                firstname = request.httprequest.form.get('firstname')
                name = request.httprequest.form.get('name')
                mobile = request.httprequest.form.get('mobile')

                # Mise à jour du lead
                vals = {
                    'immo_data_firstname': firstname,
                    'contact_name': name,
                    'mobile': mobile,
                    'motif_achat': motif_achat,
                    'est_vendeur': est_vendeur,
                    'zip_vente': zip_vente,
                    'maj_lead': True,
                }

                # Si code postal renseigné, attribution au vendeur du secteur
                if zip_vente:
                    user_id = request.env['crm.sector'].sudo().get_salesperson_by_postal_code(zip_vente)
                    if user_id:
                        vals['user_id'] = user_id

                lead.write(vals)

                # 1. Email pour investissement locatif
                if motif_achat == 'investir':
                    # Récupération du paramètre email investissement
                    invest_email = request.env['ir.config_parameter'].sudo().get_param('strategimmo2.responsable_invest_email')
                    print('invest_email', invest_email)

                    if invest_email:
                        template_values = {
                            'subject': 'Nouvelle demande d\'investissement locatif',
                            'body_html': f'''
                                        <p>Cette personne souhaite acheter pour un investissement locatif:</p>
                                        <ul>
                                            <li>Prénom: {firstname}</li>
                                            <li>Nom: {name}</li>
                                            <li>Téléphone: {mobile}</li>
                                        </ul>
                                    '''
                        }
                        lead.env['mail.mail'].sudo().create({
                            'email_to': invest_email,
                            'email_from': 'suivi.client@strategimmo.fr',
                            'subject': template_values['subject'],
                            'body_html': template_values['body_html'],
                        }).send()

                # 3. Email pour vendeur potentiel
                if est_vendeur and lead.user_id:
                    print('est_vendeur', est_vendeur)
                    print('lead.user_id', lead.user_id.name)
                    template_values = {
                        'subject': 'Cette personne envisage la vente de son bien',
                        'body_html': f'''
                                    <p>Cette personne envisage la vente de son bien:</p>
                                    <ul>
                                        <li>Prénom: {firstname}</li>
                                        <li>Nom: {name}</li>
                                        <li>Code postal du bien: {zip_vente}</li>
                                        <li>Téléphone: {mobile}</li>
                                    </ul>
                                '''
                    }
                    lead.env['mail.mail'].sudo().create({
                        'email_to': lead.user_id.email,
                        'email_from': 'suivi.client@strategimmo.fr',
                        'subject': template_values['subject'],
                        'body_html': template_values['body_html'],
                    }).send()

                return request.render('strategimmo2.update_lead_success_template')

            except Exception as e:
                return f"Erreur lors de la mise à jour: {e}"

        values = {
            'lead': lead,
        }
        return request.render('strategimmo2.update_lead_form_template', values)  # Assurez-vous d'avoir créé ce template QWeb
