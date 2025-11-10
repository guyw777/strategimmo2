from flectra import fields, api, models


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

    responsable_finance_user = fields.Many2one(
        comodel_name="res.partner",
        domain="[('is_collab','=',True),('en_fonction','=',True)]",
        string="Responsable Financements"
    )

    responsable_finance_email = fields.Char(
        string='Responsable Financements',
        config_parameter='strategimmo2.responsable_finance_email',
        help="Email du responsable des financements"
    )

    vendeur_default_user = fields.Many2one(
        comodel_name="res.partner",
        domain="[('is_collab','=',True),('en_fonction','=',True)]",
        string="Collaborateur par défaut"
    )

    company_default = fields.Many2one(
        comodel_name="res.company",
        string="Société par défaut"
    )

    company_financement = fields.Many2one(
        comodel_name="res.company",
        string="Société Financements"
    )

    team_finance = fields.Many2one(
        comodel_name="crm.team",
        string="Équipe Financements (!! Choisir une équipe dans la société de financements"
    )

    # NOUVEAU CHAMP
    simple_lead_fetchmail_ids = fields.Many2many(
        'fetchmail.server',
        'config_fetchmail_simple_lead_rel',
        'config_id',
        'fetchmail_id',
        string="Serveurs email pour processus simple",
        help="Les emails reçus via ces serveurs seront convertis directement en opportunités "
             "avec la première étape de l'équipe commerciale, sans traitement des annonces"
    )

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        ICP = self.env['ir.config_parameter'].sudo()

        # Récupération des valeurs existantes
        res.update(
            responsable_finance_user=int(ICP.get_param('responsable_finance_user', default=0)),
            vendeur_default_user=int(ICP.get_param('vendeur_default_user', default=0)),
            company_default=int(ICP.get_param('company_default', default=0)),
            company_financement=int(ICP.get_param('company_financement', default=0)),
            team_finance=int(ICP.get_param('team_finance', default=0))
        )

        # Récupération des serveurs email pour processus simple
        fetchmail_ids = ICP.get_param('simple_lead_fetchmail_ids', default='')
        if fetchmail_ids:
            fetchmail_ids = [int(id) for id in fetchmail_ids.split(',') if id]
        else:
            fetchmail_ids = []
        res.update(
            simple_lead_fetchmail_ids=[(6, 0, fetchmail_ids)]
        )

        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        param = self.env['ir.config_parameter'].sudo()

        # Sauvegarde des valeurs existantes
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

        # Sauvegarde des serveurs email pour processus simple
        fetchmail_ids = ','.join(map(str, self.simple_lead_fetchmail_ids.ids))
        param.set_param('simple_lead_fetchmail_ids', fetchmail_ids)