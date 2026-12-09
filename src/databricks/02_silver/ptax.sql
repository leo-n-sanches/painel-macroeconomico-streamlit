SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        cotacao_compra::DECIMAL(10,4) as cotacao_compra,
        cotacao_venda::DECIMAL(10,4) as cotacao_venda,
        to_timestamp(date)::DATE as date,
        paridade_compra::DECIMAL(10,4) as paridade_compra,
        paridade_venda::DECIMAL(10,4) as paridade_venda,
        tipo_boletim::STRING as tipo_boletim,
        (sha2(concat_ws('|', cotacao_venda, cotacao_compra), 256)) AS row_hash,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS start_date,
        CAST(NULL AS timestamp) AS end_date,
        CAST(true AS BOOLEAN) AS is_current

FROM bronze.painel_macro.ptax

QUALIFY row_number() OVER (
    PARTITION BY asset::STRING, to_timestamp(date)::DATE 
    ORDER BY to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") DESC
) = 1