SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        base::STRING AS base,
        date::DATE as date,
        quote::STRING AS quote,
        rate::DECIMAL(12,5) as rate,
        (sha2(concat_ws('|', rate), 256)) AS row_hash,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS start_date,
        CAST(NULL AS timestamp) AS end_date,
        CAST(true AS BOOLEAN) AS is_current

 FROM bronze.painel_macro.frankfurther
 
 QUALIFY row_number() OVER (
    PARTITION BY asset::STRING, to_timestamp(date)::DATE 
    ORDER BY to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") DESC
) = 1