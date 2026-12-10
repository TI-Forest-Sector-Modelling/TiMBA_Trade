import pandas as pd
from timba_trade.paramters.paths import ARMINGTONPATH
from timba_trade.logic.commodities import get_commodity_mapping


data = pd.read_parquet(ARMINGTONPATH)

print(data)
print(data.info())
print(data["FAO_Code"].unique())

commodity_map = get_commodity_mapping(source="fao_code",target="commodity_code")

print(commodity_map)

data["timba_code"] = data["FAO_Code"].map(commodity_map)

data = data.dropna(subset=["timba_code"]).reset_index(drop=True)

data_93 = data[data["timba_code"]==93]

print(data)

