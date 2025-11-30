import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

class data_records:
	def __init__(self, relative_folder_path:str):
		self.df = None
		self.data_location = os.path.join(os.getcwd(), relative_folder_path)
		self.years_range = [1986, 2025]

	def get_sader_data(self):
		# SADER: Secretaría de Agricultura y Desarrollo Rural
		data_location = os.path.join(self.data_location, 'cierre_agricola')
		list_csv = os.listdir(data_location)
		df_build= pd.DataFrame(columns=['year', 
								'mean_agave_price', 
								'min_agave_price', 
								'max_agave_price', 
								'agave_planted_area', 
								'agave_harvested_area'])
		for year in range(self.years_range[0], self.years_range[1]):
			for csv_name in list_csv:
				if (str(year) in csv_name) and ('Cierre' in csv_name):
					df = pd.read_csv(f'{os.path.join(data_location, csv_name)}', encoding= 'latin-1')
					df = filter_sader_info(df)
					df_build.loc[len(df_build)] = [year, 
												round(df['Precio'].mean(), 2),
												df['Precio'].min(),
												df['Precio'].max(),
												df['Sembrada'].sum(),
												df['Cosechada'].sum()]
					break
		return df_build

	def get_crt_data(self):
		# CRT: Consejo Regulador del Tequila
		data_location = os.path.join(self.data_location, 'crt')
		df = pd.read_csv(f'{os.path.join(data_location, 'crt_data.csv')}')
		df = df[['year', 'Prod_Total', 'Exp_Total', 'Total_Agave']]
		df = df.dropna()
		return df
					
	def build_df(self):
		df_sader = self.get_sader_data()
		df_crt = self.get_crt_data()
		self.df = pd.merge(df_sader, df_crt, on='year', how='outer')

	def plot_prices(self, min_max_method:str='band', save_plot:bool=False):
		if min_max_method == 'mustaches':

			plt.figure(figsize=(12, 6))
			x = self.df['year']
			y = self.df['mean_agave_price']
			yerr_lower = self.df['mean_agave_price'] - self.df['min_agave_price']
			yerr_upper = self.df['max_agave_price'] - self.df['mean_agave_price']

			plt.errorbar(
				x, y, 
				yerr=[yerr_lower, yerr_upper],  # bigotes inferior y superior
				fmt='o-',              # formato de punto (scatter)
				ecolor='gray',        # color de los bigotes
				capsize=5,            # tamaño de las “tapitas” del bigote
				color='#C00000',    # color del punto
				markersize=6,         # tamaño del marcador
			)

			plt.xlabel("Year")
			plt.ylabel("Average rural price [=] $MXN/T")
			plt.title(r"$\it{Agave\ tequilana}$ Weber var. $\it{Azul}$ average rural prices")
			plt.grid(True, linestyle="--", alpha=0.5)

			if save_plot:
				path = os.path.join(self.data_location, '../plots', 'Price evolution with mustaches.png')
				plt.savefig(path, dpi=300, bbox_inches='tight')
				print(f'Figure saved to: {path}')
	
			plt.show()
		elif min_max_method == 'band':
			x = self.df['year'].to_numpy()
			y_mean = self.df['mean_agave_price'].to_numpy()
			y_min  = self.df['min_agave_price'].to_numpy()
			y_max  = self.df['max_agave_price'].to_numpy()

			fig, ax = plt.subplots(figsize=(12, 6))

			# 1) Área entre mínimo y máximo
			ax.fill_between(
				x, y_min, y_max,
				alpha=0.20,
				color='gray',
				label='Range (min–max)'
			)

			# 2) Serie de promedios
			ax.plot(
				x, y_mean,
				color='#C00000', marker='o', linewidth=1,
				#color='red', marker='o',linestyle='--', linewidth=1.8,
				label='Average price'
			)

			# Estética
			ax.set_xlabel("Year")
			ax.set_ylabel("Average rural price [=]  $MXN/T")
			ax.set_title(r"$\it{Agave\ tequilana}$ Weber var. $\it{Azul}$ average rural prices")
			ax.grid(True, linestyle="--", alpha=0.5)
			ax.legend(loc='best')

			if save_plot:
				path = os.path.join(self.data_location, '../plots', 'Price evolution with band.png')
				plt.savefig(path, dpi=300, bbox_inches='tight')
				print(f'Figure saved to: {path}')

			plt.show()

	def plot_prices_with_surface(self, save_plot:bool=False):
		fig, ax1 = plt.subplots(figsize=(12, 6))

		ax1.plot(self.df['year'], self.df['mean_agave_price'],
				 color='#C00000', marker='o', linewidth=2, label='Average price')
		ax1.set_xlabel("Year")
		ax1.set_ylabel("Average rural price [=] $MXN/T", color='black')
		ax1.tick_params(axis='y', labelcolor='black')

		ax2 = ax1.twinx()
		ax2.plot(self.df['year'], self.df['agave_planted_area'],
				 color='#1F77B4', linestyle='-', marker='s', linewidth=1, label='Planted area')
		ax2.plot(self.df['year'], self.df['agave_harvested_area'],
				 color='#1F77B4', linestyle='-', marker='^', linewidth=1, label='Harvested area')
		ax2.set_ylabel("Surface [hectares]", color='black')
		ax2.tick_params(axis='y', labelcolor='black')

		fig.suptitle(r"$\it{Agave\ tequilana}$ Weber var. $\it{Azul}$ average rural prices and cultivated surface", fontsize=12)
		lines, labels = ax1.get_legend_handles_labels()
		lines2, labels2 = ax2.get_legend_handles_labels()
		ax2.legend(lines + lines2, labels + labels2, loc='upper left')

		ax1.grid(True, linestyle='--', alpha=0.5)

		if save_plot:
				path = os.path.join(self.data_location, '../plots', 'Price evolution and surfaces.png')
				plt.savefig(path, dpi=300, bbox_inches='tight')
				print(f'Figure saved to: {path}')
				
		plt.show()

	def plot_prices_with_tequila(self, save_plot:bool=False):
		fig, ax1 = plt.subplots(figsize=(12, 6))

		ax1.plot(self.df['year'], self.df['mean_agave_price'],
				 color='#C00000', marker='o', linewidth=2, label='Average price')
		ax1.set_xlabel("Year")
		ax1.set_ylabel("Average rural price [=] $MXN/T", color='black')
		ax1.tick_params(axis='y', labelcolor='black')

		ax2 = ax1.twinx()
		ax2.plot(self.df['year'], self.df['Prod_Total'],
				 color='#1F77B4', linestyle='-', marker='s', linewidth=1, label='Total Tequila produced')
		ax2.plot(self.df['year'], self.df['Exp_Total'],
				 color='#1F77B4', linestyle='-', marker='', linewidth=1, label='Total Tequila exported')
		ax2.set_ylabel("Tequila 40% [=] x10^6 L", color='black')
		ax2.tick_params(axis='y', labelcolor='black')

		fig.suptitle(r"$\it{Agave\ tequilana}$ Weber var. $\it{Azul}$ average rural prices and Tequila 40%", fontsize=12)
		lines, labels = ax1.get_legend_handles_labels()
		lines2, labels2 = ax2.get_legend_handles_labels()
		ax2.legend(lines + lines2, labels + labels2, loc='upper left')

		ax1.grid(True, linestyle='--', alpha=0.5)

		if save_plot:
				path = os.path.join(self.data_location, '../plots', 'Price evolution and tequila exports.png')
				plt.savefig(path, dpi=300, bbox_inches='tight')
				print(f'Figure saved to: {path}')

		plt.show()


def filter_sader_info(df:pd.DataFrame):
	df = df.copy()

	if ('Nomcultivo' not in df.columns and 'Nomcultivo Sin Um' in df.columns):
		df = df.rename(columns={'Nomcultivo Sin Um': 'Nomcultivo'})
	if ('Precio' not in df.columns and 'Preciomediorural' in df.columns):
		df = df.rename(columns={'Preciomediorural': 'Precio'})

	mask = df['Nomcultivo'].str.fullmatch('agave', case=False, na=False)
	df = df.loc[mask].copy()

	mask = df['Nomestado'].str.fullmatch('jalisco', case=False, na=False)
	df = df.loc[mask].copy()
	
	df.loc[:, 'Precio'] = pd.to_numeric(df['Precio'], errors='coerce')
	df = df.loc[df['Precio'].gt(0) & df['Precio'].notna()].copy()
	
	df.loc[:, 'Sembrada'] = pd.to_numeric(df['Sembrada'], errors='coerce')
	df.loc[:, 'Cosechada'] = pd.to_numeric(df['Cosechada'], errors='coerce')

	df = df[['Sembrada', 'Cosechada', 'Precio']]
	return df