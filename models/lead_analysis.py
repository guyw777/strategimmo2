# -*- coding: utf-8 -*-
from flectra import api, fields, models, tools


class LeadSourceAnalysis(models.Model):
    _name = 'crm.lead.source.analysis'
    _description = 'Analyse des leads par source'
    _auto = False
    _rec_name = 'source'

    source = fields.Char('Source')
    total_leads = fields.Integer('Nombre total de leads')
    updated_leads = fields.Integer('Leads mis à jour')
    seller_leads = fields.Integer('Vendeurs')
    sector_id = fields.Many2one('crm.sector', 'Secteur')

    def init(self):
        tools.drop_view_if_exists(self._cr, self._table)
        self._cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    row_number() OVER () as id,
                    source,
                    COUNT(*) as total_leads,
                    COUNT(*) FILTER (WHERE maj_lead = true) as updated_leads,
                    COUNT(*) FILTER (WHERE est_vendeur = true) as seller_leads,
                    NULL::integer as sector_id
                FROM (
                    SELECT DISTINCT ON (id) 
                        id, source, maj_lead, est_vendeur
                    FROM crm_lead
                    WHERE annonce = true
                    AND source IN ('LeBonCoin', 'SeLoger', 'Figaro Immobilier')
                ) subq
                GROUP BY source
            )
        """ % self._table)

    @api.model
    def refresh_view(self):
        self.init()
        return True


class LeadSectorAnalysis(models.Model):
    _name = 'crm.lead.sector.analysis'
    _description = 'Analyse des leads par secteur'
    _auto = False
    _rec_name = 'sector_id'

    source = fields.Char('Source')
    sector_id = fields.Many2one('crm.sector', 'Secteur')
    vendeur_count = fields.Integer('Nombre de vendeurs')

    def init(self):
        tools.drop_view_if_exists(self._cr, self._table)

        # Debug query
        self._cr.execute("""
            SELECT id, source, sector_id, est_vendeur
            FROM crm_lead
            WHERE est_vendeur = true
            AND annonce = true
            AND source IN ('LeBonCoin', 'SeLoger', 'Figaro Immobilier')
            ORDER BY source;
        """)
        results = self._cr.dictfetchall()
        for r in results:
            print(f"ID: {r['id']}, Source: {r['source']}, Secteur: {r['sector_id']}, Est vendeur: {r['est_vendeur']}")

        # Actual view creation
        self._cr.execute('''
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    row_number() OVER () as id,
                    source,
                    sector_id,
                    COUNT(*) as vendeur_count
                FROM crm_lead
                WHERE est_vendeur = true
                    AND annonce = true
                    AND source IN ('LeBonCoin', 'SeLoger', 'Figaro Immobilier')
                GROUP BY source, sector_id
            )
        ''' % self._table)

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    def write(self, vals):
        res = super(CrmLead, self).write(vals)
        # Ne rafraîchir la vue que si le contexte ne l'interdit pas
        if not self.env.context.get('skip_lead_analysis_refresh'):
            self.env['crm.lead.source.analysis'].refresh_view()
        return res

class LeadSourceAnalysisReport(models.AbstractModel):
    _name = 'report.crm.lead.source.analysis.report'
    _description = 'Rapport d\analyse des leads par source'

    @api.model
    def get_source_data(self):
        sources = ['LeBonCoin', 'SeLoger', 'Figaro Immobilier']
        data = {}

        for source in sources:
            self._cr.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN maj_lead THEN 1 ELSE 0 END) as updated,
                    SUM(CASE WHEN est_vendeur THEN 1 ELSE 0 END) as sellers
                FROM crm_lead
                WHERE annonce = True AND source = %s
            """, (source,))
            data[source] = self._cr.dictfetchone()

        return data

    @api.model
    def get_sector_data(self):
        self._cr.execute("""
            SELECT 
                s.name as sector_name,
                l.source,
                COUNT(*) as count
            FROM crm_lead l
            JOIN crm_sector s ON l.sector_id = s.id
            WHERE l.annonce = True 
                AND l.est_vendeur = True
            GROUP BY s.name, l.source
            ORDER BY s.name, l.source
        """)
        return self._cr.dictfetchall()