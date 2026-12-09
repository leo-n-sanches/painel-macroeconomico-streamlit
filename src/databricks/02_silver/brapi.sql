SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        adjusted_close::DECIMAL(10,4) as adjusted_close,
        close::DECIMAL(10,4) as close,
        to_timestamp(date)::DATE as date,
        high::DECIMAL(10,4) as high,
        low::DECIMAL(10,4) as low,
        open::DECIMAL(10,4) as open,
        volume::BIGINT as volume,
        (sha2(concat_ws('|', close, open), 256)) AS row_hash,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS start_date,
        CAST(NULL AS timestamp) AS end_date,
        CAST(true AS BOOLEAN) AS is_current

FROM bronze.painel_macro.brapi

QUALIFY row_number() OVER (
    PARTITION BY asset::STRING, to_timestamp(date)::DATE 
    ORDER BY to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") DESC
) = 1