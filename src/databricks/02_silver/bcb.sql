SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        to_date(date, "dd/MM/yyyy") as date,
        valor::DECIMAL(8,3) as valor,
        (sha2(concat_ws('|', valor), 256)) AS row_hash,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS start_date,
        CAST(NULL AS timestamp) AS end_date,
        CAST(true AS BOOLEAN) AS is_current

FROM bronze.painel_macro.bcb

QUALIFY row_number() OVER (
    PARTITION BY asset::STRING, to_date(date, "dd/MM/yyyy")
    ORDER BY to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") DESC
) = 1