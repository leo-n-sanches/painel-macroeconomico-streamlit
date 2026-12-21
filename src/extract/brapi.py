# %%

import os

import dotenv

dotenv.load_dotenv()

BRAPI_TOKEN = os.getenv("BRAPI_TOKEN")

s3_route_brapi = ["painel_macro/cdc/brapi/"]
path_storage_brapi = ["./storage/brapi/cdc/"]
data_range_brapi = "&interval=1d&range=5d"
# data_range_brapi = "&interval=1d&range=3mo" # Full load

name_list_brapi = [
    "petr4",
    "itub4",
    "vale3",
    "abev3",
    "embj3",
    "btc"
]

urls_brapi = [
    f"https://brapi.dev/api/v2/stocks/historical?symbols=PETR4{data_range_brapi}&token={BRAPI_TOKEN}",
    f"https://brapi.dev/api/v2/stocks/historical?symbols=ITUB4{data_range_brapi}&token={BRAPI_TOKEN}",
    f"https://brapi.dev/api/v2/stocks/historical?symbols=VALE3{data_range_brapi}&token={BRAPI_TOKEN}",
    f"https://brapi.dev/api/v2/stocks/historical?symbols=ABEV3{data_range_brapi}&token={BRAPI_TOKEN}",
    f"https://brapi.dev/api/v2/stocks/historical?symbols=EMBJ3{data_range_brapi}&token={BRAPI_TOKEN}",
    f"https://brapi.dev/api/v2/crypto?coin=BTC&currency=BRL{data_range_brapi}&token={BRAPI_TOKEN}"
]