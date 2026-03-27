import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

class ClinicalForecastPipeline:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.top_10_names = None
        self.predictions = {}

    def load_and_clean(self):
        """Station 1: Load Wide Data and Melt to Long Format"""
        raw_df = pd.read_excel(self.file_path)
        # Melt logic from our previous step
        visit_cols = [col for col in raw_df.columns if col != 'disease_name' and 'visits' in col]
        raw_df['Total'] = raw_df[visit_cols].sum(axis=1)
        
        # Identify Top 10
        self.top_10_names = raw_df.sort_values('Total', ascending=False).head(10)['disease_name'].tolist()
        
        df_long = raw_df[raw_df['disease_name'].isin(self.top_10_names)].melt(
            id_vars=['disease_name'], value_vars=visit_cols, var_name='date_str', value_name='visits'
        )
        
        # Date Conversion
        df_long['date'] = pd.to_datetime(df_long['date_str'].str.replace('visits_', '') + ' 2026', format='%d_%B %Y')
        self.df = df_long.sort_values(['disease_name', 'date'])
        return self

    def run_ets_forecast(self):
        """Station 2: Loop through Top 10 and apply ETS"""
        for disease in self.top_10_names:
            series = self.df[self.df['disease_name'] == disease].set_index('date')['visits']
            series = series.asfreq('D').fillna(0)
            
            try:
                # Optimized Holt-Winters for 25-day data
                model = ExponentialSmoothing(series, trend='add', seasonal='add', seasonal_periods=7).fit()
                forecast = max(0, round(model.forecast(1).iloc[0]))
            except:
                forecast = round(series.tail(7).mean()) # Fallback to 7-day average
                
            self.predictions[disease] = forecast
        return self

    def get_summary(self):
        """Station 3: Output the final report"""
        report = pd.DataFrame(self.predictions.items(), columns=['Disease', 'Forecast_Tomorrow'])
        total = report['Forecast_Tomorrow'].sum()
        return report, total

# --- EXECUTION ---
pipeline = ClinicalForecastPipeline('Patient Diagnosis.xlsx')
forecast_table, total_patients = pipeline.load_and_clean().run_ets_forecast().get_summary()

print(forecast_table)
print(f"Total Clinic Forecast: {total_patients}")