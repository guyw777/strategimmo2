from flectra import fields,api,models

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    responsable_invest_email = fields.Char(
        string='Responsable Investissements Locatifs',
        config_parameter='strategimmo2.responsable_invest_email',
        help="Email du responsable des investissements locatifs"
    )

    responsable_invest_email_cc = fields.Char(
        string='CC Investissements Locatifs',
        config_parameter='strategimmo2.responsable_invest_email_cc',
        help="Email en copie pour les investissements locatifs"
    )

    responsable_invest_email_cc2 = fields.Char(
        string='CC2 Investissements Locatifs',
        config_parameter='strategimmo2.responsable_invest_email_cc2',
        help="Email en copie2 pour les investissements locatifs"
    )

    responsable_finance_user = fields.Many2one(comodel_name="res.partner",
                                            domain="[('is_collab','=',True),('en_fonction','=',True)]",
                                            string="Responsable Financements"
                                               )
    responsable_finance_email = fields.Char(
        string='Responsable Financements',
        config_parameter='strategimmo2.responsable_finance_email',
        help="Email du responsable des financements"
    )



    vendeur_default_user = fields.Many2one(comodel_name="res.partner",
                                            domain="[('is_collab','=',True),('en_fonction','=',True)]",
                                            string="Collaborateur par défaut")

    company_default = fields.Many2one(comodel_name="res.company", string="Société par défaut")
    company_financement = fields.Many2one(comodel_name="res.company", string="Société Financements")
    team_finance = fields.Many2one(comodel_name="crm.team", string="Équipe Financements (!! Choisir une équipe dans la société de financements")

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        res.update(
            responsable_finance_user=int(self.env['ir.config_parameter'].sudo().get_param('responsable_finance_user')),
            vendeur_default_user=int(self.env['ir.config_parameter'].sudo().get_param('vendeur_default_user')),
            company_default=int(self.env['ir.config_parameter'].sudo().get_param('company_default')),
            company_financement=int(self.env['ir.config_parameter'].sudo().get_param('company_financement')),
            team_finance=int(self.env['ir.config_parameter'].sudo().get_param('team_finance'))
        )
        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        param = self.env['ir.config_parameter'].sudo()
        responsable_finance_user = self.responsable_finance_user.id or False
        vendeur_default_user = self.vendeur_default_user.id or False
        company_default = self.company_default.id or False
        company_financement = self.company_financement.id or False
        team_finance = self.team_finance.id or False
        param.set_param('team_finance', team_finance)
        param.set_param('company_default', company_default)
        param.set_param('company_financement', company_financement)
        param.set_param('responsable_finance_user', responsable_finance_user)
        param.set_param('vendeur_default_user', vendeur_default_user)


