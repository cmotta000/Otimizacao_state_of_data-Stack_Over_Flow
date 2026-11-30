MERGE INTO state_of_data AS s
USING (
    SELECT t.*,
           CASE WHEN t.ano >= 2022 THEN
                100 * t.serie_tech_total
                    / NULLIF(MAX(t.serie_tech_total) FILTER (WHERE t.ano = 2022) OVER (PARTITION BY t.uf), 0)
           END AS indice_tech_base2022
    FROM trends t
) AS t
   ON s.uf_onde_mora = t.uf
  AND s.ano          = t.ano
WHEN MATCHED THEN
    UPDATE SET serie_tech_total     = t.serie_tech_total,
               nivel_tech           = t.nivel_tech,
               indice_tech_base2022 = t.indice_tech_base2022,
               baixo_volume         = t.baixo_volume,
               caso_merge           = 'WHEN MATCHED'
WHEN NOT MATCHED BY SOURCE AND s.uf_onde_mora = 'EXTERIOR' THEN
    DELETE
WHEN NOT MATCHED BY SOURCE THEN
    UPDATE SET caso_merge = 'WHEN NOT MATCHED BY SOURCE'
WHEN NOT MATCHED BY TARGET THEN
    DO NOTHING;