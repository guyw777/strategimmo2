# -*- coding: utf-8 -*-
from flectra import http
from flectra.http import Controller, route, request
from flectra import models, fields, api, _
from flectra.release import description
import logging
_logger = logging.getLogger(__name__)


class MyModuleController2(http.Controller):
    # _name = 'strategimmo2.controller'
    # _description = 'Strategimmo2 Controller'

    @http.route(['/strategimmo2/update_lead2/<string:token>'], type='http', auth='public', website=True, sitemap=False)
    def update_lead2(self, token, **kw):
        lead = request.env['crm.lead'].sudo().search([('access_token', '=', token)], limit=1)

        if not lead:
            return "Token invalide ou expiré."


        if lead.maj_lead:
            return request.render('strategimmo2.update_lead2_maj_done_template')
            #return "Les informations ont déjà été mises à jour."

        # Détermine quel template utiliser en fonction de annonce_location
        #template_name = 'strategimmo2.update_lead_location_template' if lead.location_annonce else 'strategimmo2.update_lead_form_template'
        template_name = 'strategimmo2.update_lead_form_template'

        if request.httprequest.method == 'POST':
            try:
                # Récupération des données du formulaire
                motif_achat = request.httprequest.form.get('motif_achat')
                zip_vente = request.httprequest.form.get('zip_vente')
                est_vendeur_str = request.httprequest.form.get('est_vendeur')
                est_vendeur = est_vendeur_str == 'true' if est_vendeur_str is not None else bool(zip_vente)
                firstname = request.httprequest.form.get('firstname')
                name = request.httprequest.form.get('name')
                mobile = request.httprequest.form.get('mobile')
                financement = request.httprequest.form.get('financement')

                # Mise à jour du lead
                valeurs = {
                    'immo_data_firstname': firstname,
                    'contact_name': name,
                    'mobile': mobile,
                    'motif_achat': motif_achat,
                    'est_vendeur': est_vendeur,
                    'zip_vente': zip_vente,
                    'maj_lead': True,
                    'color': '10',
                    'financement': financement,
                }
                print('Lead mis à jour')
                ## Si code postal renseigné, attribution au vendeur du secteur
                '''
                partenaire_id = int(request.env['ir.config_parameter'].sudo().get_param('vendeur_default_user'))
                if zip_vente:
                    print('zip_vente', zip_vente)
                    user_id = request.env['crm.sector'].sudo().assign_lead_by_sector_with_team_check(lead.id, zip_vente, None)
                    print('user_id', user_id)
                    #user_id = request.env['crm.sector'].sudo().get_salesperson_by_postal_code(zip_vente)
                    if user_id:
                        valeurs['user_id'] = user_id
                    elif partenaire_id:
                        res = request.env['res.users'].sudo().search([('partner_id', '=', partenaire_id)], limit=1)
                        valeurs['user_id'] = res.id
                    vendeur_stage = request.env['ir.config_parameter'].sudo().get_param('immodata_default_stage')
                    if vendeur_stage:
                        valeurs['stage_id'] = int(vendeur_stage)
                    sector_id = request.env['crm.sector'].sudo().get_sector_by_postal_code(zip_vente)
                    if sector_id:
                        valeurs['sector_id'] = sector_id
                lead.with_context(mail_auto_subscribe_no_notify=True, tracking_disable=True).write(valeurs)
                request.env['crm.lead.source.analysis'].sudo().refresh_view()
                '''
                if zip_vente:
                    vendeur_stage = request.env['ir.config_parameter'].sudo().get_param('immodata_default_stage')
                    if vendeur_stage:
                        valeurs['stage_id'] = int(vendeur_stage)
                    sector_id = request.env['crm.sector'].sudo().get_sector_by_postal_code(zip_vente)
                    if sector_id:
                        valeurs['sector_id'] = sector_id
                lead.with_context(mail_auto_subscribe_no_notify=True, tracking_disable=True).write(valeurs)
                request.env['crm.lead.source.analysis'].sudo().refresh_view()

                # 1. Email pour investissement locatif
                if motif_achat == 'investir':
                    # Récupération du paramètre email investissement
                    invest_email = request.env['ir.config_parameter'].sudo().get_param('strategimmo2.responsable_invest_email')
                    invest_email_cc = request.env['ir.config_parameter'].sudo().get_param(
                        'strategimmo2.responsable_invest_email_cc')
                    invest_email_cc2 = request.env['ir.config_parameter'].sudo().get_param(
                        'strategimmo2.responsable_invest_email_cc2')
                    print('invest_email', invest_email)
                    print('invest_email_cc', invest_email_cc)


                    if invest_email:
                        mail_vals = {
                            'email_to': invest_email,
                            'email_from': 'suivi.client@strategimmo.fr',
                            'subject': 'Nouvelle demande d\'investissement locatif',
                            'body_html': f'''
                                        <ul></ul><table border="0" cellpadding="0" cellspacing="0" style="padding-top:16px;background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tbody><tr><td align="center">
<table border="0" cellpadding="0" cellspacing="0" width="590" style="padding:16px;background-color: white; color: #454748; border-collapse:separate;">
<tbody>
    <!-- HEADER -->
    <tr>
        <td align="center" style="min-width:590px;">
            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                <tbody><tr>
                
                <td valign="middle">
                    <span style="font-size:10px;">&nbsp;</span><span style="font-size: 12px;">A l'attention du service <b>Investissements Locatifs</b></span><span style="white-space:pre;">	</span></td><td valign="middle" align="right"><img src="/web/image/6212-ffaf6f7b/Logo%20Strateg%201.png" style="padding:0px;margin: 0px; height: auto; width: 80px;" class="" data-original-title="" title="" aria-describedby="tooltip450294"></td></tr>
                <tr><td colspan="2" style="text-align:center;">
                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                </td></tr>
            </tbody></table>
        </td>
    </tr>
    <!-- CONTENT -->
    <tr>
        <td align="center" style="min-width:590px;">
            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                <tbody><tr>
                
                <td valign="top" style="font-size:13px;">
                    <div> Cher responsable,<br><br>Une personne à répondu à notre demande de complément d'information à la suite de son intérêt pour l'annonce {lead.reference_annonce} à {lead.ville_annonce or ' ? '} sur le portail {lead.source}
                    <br>Cette personne envisage son projet d'acquisition dans le cadre d'un <b>investissement locatif.</b><br>Voici ses coordonnées:<br>
                    <ul>
                                        <li>Prénom: {lead.immo_data_firstname or ' '}</li>
                                        <li>Nom: {name}</li>
                                        <li>Téléphone: {mobile}</li>
                                        <li>Email: {lead.email_from}</li>
                    </ul>
                    <br>
                        </div> Cordialement,<br><br>Le service de suivi clients<br></div>
                </td></tr>
                <tr><td style="text-align:center;">
                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                </td></tr>
                </tbody></table>
        </td>
    </tr>
    <!-- FOOTER -->
    <tr>
        <td align="center" style="min-width:590px;">
            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                <tbody><tr><td valign="middle" align="left">
                    </td></tr><tr><td valign="middle" align="left" style="opacity:0.7;">
                </td></tr>
            </tbody></table>
        </td>
    </tr>
</tbody>
</table>
</td></tr>
<!-- POWERED BY -->
<tr><td align="center" style="min-width:590px;">
    <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
      <tbody><tr><td style="text-align:center;font-size: 13px;">
        Propulsé par <font color="#009efb">Strategimmo</font></td></tr>
    </tbody></table>
</td></tr>
</tbody></table>
                                    '''
                        }
                        # Création et envoi immédiat de l'email
                        mail = request.env['mail.mail'].sudo().create(mail_vals)
                        mail.sudo().send(raise_exception=False)
                        if invest_email_cc:
                            mail_vals['email_to'] = invest_email_cc
                            mail = request.env['mail.mail'].sudo().create(mail_vals)
                            mail.sudo().send(raise_exception=False)
                        if invest_email_cc2:
                            mail_vals['email_to'] = invest_email_cc2
                            mail = request.env['mail.mail'].sudo().create(mail_vals)
                            mail.sudo().send(raise_exception=False)

                # 3. Email pour vendeur potentiel
                print('est_vendeur', lead.est_vendeur)
                print('lead.user_id', lead.user_id.name)
                print('lead.collab_reference', lead.collab_reference)
                if lead.est_vendeur and lead.user_id and lead.collab_reference:
                    print('préparation du mail pour signaler le vendeur au commercial')
                    mail_vals = {
                        'email_to': lead.user_id.email,
                        'email_from': 'suivi.client@strategimmo.fr',
                        'subject': 'Cette personne envisage la vente de son bien',
                        'body_html': f'''
                                    <ul></ul><table border="0" cellpadding="0" cellspacing="0" style="padding-top:16px;background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tbody><tr><td align="center">
<table border="0" cellpadding="0" cellspacing="0" width="590" style="padding:16px;background-color: white; color: #454748; border-collapse:separate;">
<tbody>
    <!-- HEADER -->
    <tr>
        <td align="center" style="min-width:590px;">
            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                <tbody><tr><td valign="middle">
                    <span style="font-size:10px;">Bonjour</span><br><span style="font-size:20px;font-weight: bold;">{lead.user_id.name} </span>
                </td><td valign="middle" align="right">
                    <img src="/web/image/6212-ffaf6f7b/Logo%20Strateg%201.png" style="padding:0px;margin: 0px; height: auto; width: 80px;" class="o_we_selected_image">
                </td></tr>
                <tr><td colspan="2" style="text-align:center;">
                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                </td></tr>
            </tbody></table>
        </td>
    </tr>
    <!-- CONTENT -->
    <tr>
        <td align="center" style="min-width:590px;">
            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                <tbody><tr><td valign="top" style="font-size:13px;">
                    <div> Cher {lead.user_id.name},<br><br>Une personne à répondu à notre demande de complément d'information à la suite de son intérêt pour l'annonce {lead.source} à {lead.ville_annonce or ' ? '}
                    <br><b>Cette personne envisage la vente de son bien</b> dans le cadre de son projet d'acquisition.<br>Voici ses coordonnées:<br>
                    <ul>
                                        <li>Prénom: {lead.immo_data_firstname or ' '}</li>
                                        <li>Nom: {name}</li>
                                        <li>Code postal du bien: {zip_vente}</li>
                                        <li>Téléphone: {mobile or ' '}</li>
                                        <li>Email: {lead.email_from}</li>
                                        <li>Réf. annonce {lead.reference_annonce or ' '}</li>
                                    </ul>
                    <br>
                        <br>N'hésitez pas à vous connecter sur le CRM Strategimmo où vous trouverez la fiche complète et des facilités de suivi de ce prospect.<br><br>Votre identifiant est <strong>{lead.user_id.login}</strong><br> Pour accéder à votre compte, vous pouvez utiliser le lien suivant: <div style="margin:16px 0px 16px 0px;"><a href="/web/login?auth_login={lead.user_id.login}" style="background-color:#009EFB;padding: 8px 16px 8px 16px; text-decoration: none; color: #fff; border-radius: 5px; font-size:13px;"> Voir mon compte </a></div> Cordialement,<br><br>Le service de suivi clients<br></div>
                </td></tr>
                <tr><td style="text-align:center;">
                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                </td></tr>
            </tbody></table>
        </td>
    </tr>
    <!-- FOOTER -->
    <tr>
        <td align="center" style="min-width:590px;">
            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                <tbody><tr><td valign="middle" align="left">
                    </td></tr><tr><td valign="middle" align="left" style="opacity:0.7;">
                </td></tr>
            </tbody></table>
        </td>
    </tr>
</tbody>
</table>
</td></tr>
<!-- POWERED BY -->
<tr><td align="center" style="min-width:590px;">
    <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
      <tbody><tr><td style="text-align:center;font-size: 13px;">
        Propulsé par <font color="#009efb">Strategimmo</font></td></tr>
    </tbody></table>
</td></tr>
</tbody></table>
                                '''
                    }
                    # Création et envoi immédiat de l'email
                    mail = request.env['mail.mail'].sudo().create(mail_vals)
                    mail.sudo().send(raise_exception=False)
                    print("email pour signaler vendeur envoyé au commercial")

                # 3b. Email pour vendeur potentiel au responsable agence
                if lead.est_vendeur and lead.user_id and (lead.collab_reference == False):
                    print('préparation du mail pour signaler le vendeur au responsable agence')
                    mail_vals = {
                        'email_to': lead.user_id.email,
                        'email_from': 'suivi.client@strategimmo.fr',
                        'subject': 'Cette personne envisage la vente de son bien',
                        'body_html': f'''
                                                    <ul></ul><table border="0" cellpadding="0" cellspacing="0" style="padding-top:16px;background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tbody><tr><td align="center">
                <table border="0" cellpadding="0" cellspacing="0" width="590" style="padding:16px;background-color: white; color: #454748; border-collapse:separate;">
                <tbody>
                    <!-- HEADER -->
                    <tr>
                        <td align="center" style="min-width:590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tbody><tr><td valign="middle">
                                    <span style="font-size:10px;">Bonjour</span><br><span style="font-size:20px;font-weight: bold;">{lead.user_id.name} </span>
                                </td><td valign="middle" align="right">
                                    <img src="/web/image/6212-ffaf6f7b/Logo%20Strateg%201.png" style="padding:0px;margin: 0px; height: auto; width: 80px;" class="o_we_selected_image">
                                </td></tr>
                                <tr><td colspan="2" style="text-align:center;">
                                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                                </td></tr>
                            </tbody></table>
                        </td>
                    </tr>
                    <!-- CONTENT -->
                    <tr>
                        <td align="center" style="min-width:590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tbody><tr><td valign="top" style="font-size:13px;">
                                    <div> Cher responsable d'agence,<br><br>Une personne à répondu à notre demande de complément d'information à la suite de son intérêt pour l'annonce {lead.source} à {lead.ville_annonce or ' ? '}
                                    <br>N'ayant pu récupérer les informations du vendeur à partir de la référence de l'annonce, nous avons donc choisi de vous contacter en tant que <b>responsable d'agence</b>.<br>
                                    <br>
                                    <b>Cette personne envisage la vente de son bien</b> dans le cadre de son projet d'acquisition.<br>Voici ses coordonnées:<br>
                                    
                                    <ul>
                                                        <li>Prénom: {lead.immo_data_firstname or ' '}</li>
                                                        <li>Nom: {name}</li>
                                                        <li>Code postal du bien: {zip_vente or ' '}</li>
                                                        <li>Téléphone: {mobile or ' '}</li>
                                                        <li>Email: {lead.email_from}</li>
                                                        <li>Réf. annonce {lead.reference_annonce or ' '}</li>
                                                    </ul>
                                    <br>
                                        <br>N'hésitez pas à vous connecter sur le CRM Strategimmo où vous trouverez la fiche complète et des facilités de suivi de ce prospect.<br><br>Votre identifiant est <strong>{lead.user_id.login}</strong><br> Pour accéder à votre compte, vous pouvez utiliser le lien suivant: <div style="margin:16px 0px 16px 0px;"><a href="/web/login?auth_login={lead.user_id.login}" style="background-color:#009EFB;padding: 8px 16px 8px 16px; text-decoration: none; color: #fff; border-radius: 5px; font-size:13px;"> Voir mon compte </a></div> Cordialement,<br><br>Le service de suivi clients<br></div>
                                </td></tr>
                                <tr><td style="text-align:center;">
                                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                                </td></tr>
                            </tbody></table>
                        </td>
                    </tr>
                    <!-- FOOTER -->
                    <tr>
                        <td align="center" style="min-width:590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tbody><tr><td valign="middle" align="left">
                                    </td></tr><tr><td valign="middle" align="left" style="opacity:0.7;">
                                </td></tr>
                            </tbody></table>
                        </td>
                    </tr>
                </tbody>
                </table>
                </td></tr>
                <!-- POWERED BY -->
                <tr><td align="center" style="min-width:590px;">
                    <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
                      <tbody><tr><td style="text-align:center;font-size: 13px;">
                        Propulsé par <font color="#009efb">Strategimmo</font></td></tr>
                    </tbody></table>
                </td></tr>
                </tbody></table>
                                                '''
                    }
                    # Création et envoi immédiat de l'email
                    mail = request.env['mail.mail'].sudo().create(mail_vals)
                    mail.sudo().send(raise_exception=False)
                    print("email pour signaler vendeur envoyé au chef d'équipe")

                # 4. Email pour financement
                print("financement?", financement)
                if financement:
                    print("financement = True")
                    # Récupération du paramètre email financement
                    partenaire_id = int(request.env['ir.config_parameter'].sudo().get_param(
                        'responsable_finance_user'))
                    print('partenaire_id', partenaire_id)
                    if partenaire_id:
                        res = request.env['res.users'].sudo().search([('partner_id', '=', partenaire_id)], limit=1)
                        #valeurs['user_id'] = res.id
                        finance_email = res.email
                        print('finance_email', finance_email)


                        if finance_email:
                            mail_vals = {
                                'email_to': finance_email,
                                'email_from': 'suivi.client@strategimmo.fr',
                                'subject': 'Nouveau besoin de financement',
                                'body_html': f'''
                                                        <ul></ul><table border="0" cellpadding="0" cellspacing="0" style="padding-top:16px;background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tbody><tr><td align="center">
                <table border="0" cellpadding="0" cellspacing="0" width="590" style="padding:16px;background-color: white; color: #454748; border-collapse:separate;">
                <tbody>
                    <!-- HEADER -->
                    <tr>
                        <td align="center" style="min-width:590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tbody><tr>

                                <td valign="middle">
                                    <span style="font-size:10px;">&nbsp;</span><span style="font-size: 12px;">A l'attention du service <b>Financements Bancaires</b></span><span style="white-space:pre;">	</span></td><td valign="middle" align="right"><img src="/web/image/6212-ffaf6f7b/Logo%20Strateg%201.png" style="padding:0px;margin: 0px; height: auto; width: 80px;" class="" data-original-title="" title="" aria-describedby="tooltip450294"></td></tr>
                                <tr><td colspan="2" style="text-align:center;">
                                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                                </td></tr>
                            </tbody></table>
                        </td>
                    </tr>
                    <!-- CONTENT -->
                    <tr>
                        <td align="center" style="min-width:590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tbody><tr>

                                <td valign="top" style="font-size:13px;">
                                    <div> Cher responsable,<br><br>Une personne à répondu à notre demande de complément d'information à la suite de son intérêt pour l'annonce {lead.reference_annonce or ' '} à {lead.ville_annonce or ' ? '} sur le portail {lead.source}
                                    <br>Cette personne a signalé son besoin d'un <b>financement bancaire</b> pour réaliser son projet<br>Voici ses coordonnées:<br>
                                    <ul>
                                                        <li>Prénom: {lead.immo_data_firstname or ' '}</li>
                                                        <li>Nom: {name}</li>
                                                        <li>Téléphone: {mobile or ' '}</li>
                                                        <li>Email: {lead.email_from}</li>
                                                        <li>Réf. annonce {lead.reference_annonce or ' '}</li>
                                                    </ul>
                                    <br>
                                        </div> Cordialement,<br><br>Le service de suivi clients<br></div>
                                </td></tr>
                                <tr><td style="text-align:center;">
                                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;">
                                </td></tr>
                            </tbody></table>
                        </td>
                    </tr>
                    <!-- FOOTER -->
                    <tr>
                        <td align="center" style="min-width:590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tbody><tr><td valign="middle" align="left">
                                    </td></tr><tr><td valign="middle" align="left" style="opacity:0.7;">
                                </td></tr>
                            </tbody></table>
                        </td>
                    </tr>
                </tbody>
                </table>
                </td></tr>
                <!-- POWERED BY -->
                <tr><td align="center" style="min-width:590px;">
                    <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width:590px;background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
                      <tbody><tr><td style="text-align:center;font-size: 13px;">
                        Propulsé par <font color="#009efb">Strategimmo</font></td></tr>
                    </tbody></table>
                </td></tr>
                </tbody></table>
                                                    '''
                            }
                            # Création et envoi immédiat de l'email
                            print("mail_vals financement: ", mail_vals)
                            print('lead.collab_reference', lead.collab_reference)
                            mail = request.env['mail.mail'].sudo().create(mail_vals)
                            mail.sudo().send(raise_exception=False)

                            if not lead.is_financement_lead and not lead.financement_lead_id:
                                request.env['crm.lead'].sudo().with_context(
                                    mail_auto_subscribe_no_notify=True,
                                    tracking_disable=True
                                ).create_financement_lead(lead.id)


                lead.with_context(mail_auto_subscribe_no_notify=True, tracking_disable=True).sudo().write(valeurs)

                return request.render('strategimmo2.update_lead_success_template')

            except Exception as e:
                return f"Erreur lors de la mise à jour: {e}"

        values = {
            'lead': lead,
            # Pour debug
            'debug_info': {
                'contact_name': lead.contact_name,
                'immo_data_firstname': lead.immo_data_firstname,
                'mobile': lead.mobile,
                'motif_achat': lead.motif_achat,
                'zip_vente': lead.zip_vente,
                'est_vendeur': lead.est_vendeur,
                'financement': lead.financement,
            }
        }
        # Log pour debug
        _logger.info("Valeurs passées au template: %s", values['debug_info'])
        return request.render(template_name, values)  # Assurez-vous d'avoir créé ce template QWeb

#strategimmo2.responsable_finance_email