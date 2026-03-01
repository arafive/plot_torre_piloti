
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from matplotlib import font_manager
from metpy.calc import wind_components
from metpy.units import units

import locale
locale.setlocale(locale.LC_ALL, 'italian')

font_files = font_manager.findSystemFonts(fontpaths='/home/cfmi.arpal.org/daniele.carnevale/Scrivania/daniele/Helvetica')
for font_file in font_files:
    font_manager.fontManager.addfont(font_file)

plt.rc('font', family='Helvetica', weight='normal', size=8)

work_dir = '/mnt/isilon-arpal/agcmi00a00_comune/archivio/Archivio_Allerte/2024/202407_BollettinoSpeciale_TorrePiloti'
os.chdir(work_dir)
output_dir = f'{work_dir}/dati_anemometro'

# %%
lista_file_txt = sorted([x for x in os.listdir(output_dir) if x.endswith('.txt')])[-3:]

df_unico = pd.DataFrame()

t_inizio = pd.to_datetime(lista_file_txt[0].split('-')[-1].split('.')[0], format='%Y%m%d')

for f in lista_file_txt:
    df = pd.read_csv(f'{output_dir}/{f}', skiprows=13, sep=';', header=None)
    nome_plot = f.split('-')[-1].split('.')[0]
    
    nomi_colonne = pd.read_csv(f'{output_dir}/{f}', header=None).iloc[9].tolist()
    nomi_colonne = nomi_colonne[0].split(';')[1:]
    
    unit = pd.read_csv(f'{output_dir}/{f}', header=None).iloc[10].tolist()
    unit = unit[0].split(';')[1:]
    
    colonne = [f'{x} [{y}]' for x, y in zip(nomi_colonne, unit)]
    
    df = df.set_index(pd.to_datetime(df[0], format='%d/%m/%y %H:%M:%S'))
    df = df.drop(0, axis=1)
    df.index.name = None
    df.columns = colonne
    
    nome_plot = f.split('-')[-1].split('.')[0]
    # df.to_csv(f"{output_dir}/{nome_plot}.csv", index=True, header=True, mode='w', sep=';')
    
    df['mean Vento velocità [km/h]'] = df['mean Vento velocità [m/s]'] * 3.6
    
    # df['mean Vento velocità [km/h]'].plot()
    # plt.ylabel('mean Vento velocità [km/h]')
    # plt.ylim(0, 30)
    # plt.savefig(f'{output_dir}/{nome_plot}.png', dpi=600, format='png', bbox_inches='tight')
    # plt.close()
    
    # df = df.loc[f"{nome_plot[0:4]}-{nome_plot[4:6]}-{nome_plot[6:]} 00:00:00":f"{nome_plot[0:4]}-{nome_plot[4:6]}-{nome_plot[6:]} 11:20:00"]

    df_unico = pd.concat([df_unico, df], axis=0)
    
t_fine = pd.to_datetime(nome_plot, format='%Y%m%d') + pd.DateOffset(hours=24)
time_range = pd.date_range(t_inizio, t_fine, freq='10min')

# %%
df_unico = df_unico.reindex(time_range)


def plot_unico(barbette):
    df_unico['mean Vento velocità [km/h]'].plot(lw=1, figsize=(12, 4))
    direzione = df_unico['mean Vento direzione [°]'].values * units.deg
    step = 4
    
    if barbette:
        nodi = df_unico['mean Vento velocità [m/s]'].values * 1.943 * units('kt')
        componenti = np.array(wind_components(nodi, direzione), dtype=np.float32)
        u, v = componenti[0, :], componenti[1, :]
        plt.barbs(df_unico.index[::step],
                  np.ones(len(df_unico.index[::step])),
                  u[::step],
                  v[::step],
                  pivot='middle',
                  length=4,
                  linewidth=0.5
                  )
    else:
        modulo = df_unico['mean Vento velocità [m/s]'].values * units('m/s')
        componenti = np.array(wind_components(modulo, direzione)) / modulo # normalizzo per avere le frecce tutte della stessa lunghezza
        u, v = componenti[0, :], componenti[1, :]
        
        plt.quiver(df_unico.index[::step],
                   np.ones(len(df_unico.index[::step])),
                   u[::step],
                   v[::step],
                   pivot='middle',
                   width=0.001,
                   scale=100,
                   headwidth=4,
                   headlength=5,
                   headaxislength=4.5)
        
    plt.ylabel('mean Vento velocità [km/h]')
    plt.xlabel('Ora locale')
    plt.ylim(0, 30)
    plt.grid(axis='both', lw=0.25)
    plt.savefig(f'{output_dir}/plot_unico.png', dpi=600, format='png', bbox_inches='tight')
    plt.close()
    

plot_unico(True)
    
print('\n\nDone')
