import os
import pandas as pd
import requests
import sqlite3
import zipfile


def main():
    years = [x for x in range(1947, 2026)] # range is exclusive -> LESS THAN 2026

    fetch_retrosheet_data_by_years(years)


def fetch_retrosheet_data_by_years(years):
    # Create the SQLite DB
    sqlite_connection = sqlite3.connect('retrosheet.db')

    # Base URL for retrosheet zips
    plays_url_base = 'https://www.retrosheet.org/downloads/plays/[YEAR]plays.zip'

    # Where to download/extract zips
    plays_dir = os.path.join('data', 'plays')
    zips_dir = os.path.join('data', 'zips')

    # Make dirs
    os.makedirs(plays_dir, exist_ok=True)
    os.makedirs(zips_dir, exist_ok=True)

    for year in years:
        # Zip path for year
        zip_file_path = os.path.join(zips_dir, f'{year}plays.zip')

        try:
            print(f'Downloading retrosheet plays data for {year}...')
            response = requests.get(plays_url_base.replace('[YEAR]', str(year)))
            response.raise_for_status()

            with open(zip_file_path, 'wb') as file:
                file.write(response.content)

            print(f'{year} downloaded.')

        except Exception as e:
            print(e)


        print(f'Extracting {year}...')

        with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
            zip_ref.extractall(plays_dir)

        print(f'Extracted {year} plays zip')

        print(f'Inserting {year} into DB')
        df = pd.read_csv(os.path.join(plays_dir, f'{year}plays.csv'))
        df.to_sql('plays_raw', sqlite_connection, if_exists='append', index=False)

    sqlite_connection.close()

if __name__ == '__main__':
    main()