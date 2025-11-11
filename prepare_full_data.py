import pandas as pd
import geopandas as gpd
import folium
print("Библиотеки импортированы.")

# Пути к файлам
CONSUMPTION_DATA_PATH = './consumption.parquet'
SHAPEFILE_PATH = './shapefile.shp'

# Загружаем данные СберИндекс
df_consumption = pd.read_parquet(CONSUMPTION_DATA_PATH)
print("Данные о расходах:")
print(df_consumption.count())
# Загружаем геоданные
gdf_municipalities = gpd.read_file(SHAPEFILE_PATH)
print("\nГеоданные:")
print(gdf_municipalities.nunique())
print(gdf_municipalities.iloc[-1])

df_agg = (
    df_consumption
    .groupby('territory_id')
    .agg(
        avg_consumption=('value', 'mean'),
        date=('date', 'first'),
        category=('category', 'first')
    )
    .reset_index()
)
df_agg.rename(columns={'value': 'avg_consumption'}, inplace=True)

# Объединяем таблицы

print(df_agg.iloc[-1])
merged_gdf = gdf_municipalities.merge(
df_agg,
left_on='db_j4c1v_h',
right_on='territory_id',
how='left' # 'left' сохраняет все полигоны, даже если для них нет данных
)
print(merged_gdf.columns)
# merged_gdf.to_parquet('full_merged_data.parquet')
# Проверка результата
matched_rows = merged_gdf['avg_consumption'].notna().sum()
total_rows = len(merged_gdf)
print(f"Объединение завершено. Найдено соответствий для {matched_rows} из {total_rows} муниципалитетов.")
assert matched_rows > 0, "Не найдено ни одного соответствия. Проверьте имена и типы ключей!"

final_gdf = merged_gdf[['geometry','oktmo','name','date','category','avg_consumption']]
print(final_gdf.iloc[-1])
final_gdf.to_parquet('full_merged_data.parquet',geometry_encoding='geoarrow')

