import pandas as pd
import tarfile
import gzip
import os
import io

def find_header_and_read(f):
    try:
        content = f.read()
        if isinstance(content, bytes):
            content = content.decode('utf-8', errors='replace')
        
        all_lines = content.splitlines()
        
        start_idx = -1
        for i, line in enumerate(all_lines):
            if line.strip().startswith('Molecule,'):
                start_idx = i
                break
        
        if start_idx != -1:
            data_str = '\n'.join(all_lines[start_idx:])
            df = pd.read_csv(io.StringIO(data_str), dtype=str)
            return df
        else:
            return None
            
    except Exception as e:
        print(f"Error reading file: {e}")
        return None

def process_prospective():
    print("Processing pria_prospective.csv.gz...")
    with gzip.open('download/pria_prospective.csv.gz', 'rt') as f:
        df = find_header_and_read(f)
        if df is not None:
            df['source'] = 'prospective'
            return df
    return None

def process_rmi_cv():
    print("Processing pria_rmi_cv.tar.gz...")
    dfs = []
    with tarfile.open('download/pria_rmi_cv.tar.gz', 'r:gz') as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.endswith('.csv'):
                f = tar.extractfile(member)
                df = find_header_and_read(f)
                if df is not None:
                    df['source'] = f'rmi_cv_{os.path.basename(member.name)}'
                    dfs.append(df)
    return pd.concat(dfs, ignore_index=True) if dfs else None

def main():
    dfs = []
    
    df_pros = process_prospective()
    if df_pros is not None:
        dfs.append(df_pros)
        
    df_rmi = process_rmi_cv()
    if df_rmi is not None:
        dfs.append(df_rmi)
        
    if not dfs:
        raise ValueError("No data found!")
        
    full_df = pd.concat(dfs, ignore_index=True, sort=False)
    
    # Clean column names first to lower case
    full_df.columns = [c.strip().replace(' ', '_').replace('%', 'pct').replace('/', '_').lower() for c in full_df.columns]
    
    # Rename map
    rename_map = {
        'molecule': 'compound_id',
        'keck_pria_as_retest': 'pria_retest_active',
        'keck_pria_continuous': 'pria_inhibition_pct',
        'keck_pria_fp_data': 'pria_fp_value',
        'keck_rmi_cdd': 'rmi_active',
        'fp_counts_pct_inhibition': 'rmi_inhibition_pct'
    }
    full_df = full_df.rename(columns=rename_map)
    
    # Ensure SMILES column exists
    if 'smiles' not in full_df.columns:
        raise ValueError("SMILES column missing!")
        
    # Drop rows without SMILES
    full_df = full_df.dropna(subset=['smiles'])
    full_df = full_df[full_df['smiles'].astype(str).str.strip() != '']
    
    # Drop duplicates
    full_df = full_df.drop_duplicates()
    
    # Drop fingerprints
    if 'fingerprints' in full_df.columns:
        full_df = full_df.drop(columns=['fingerprints'])
    
    # Convert numeric columns
    for col in full_df.columns:
        if col in ['smiles', 'compound_id', 'source']:
            continue
        try:
            full_df[col] = pd.to_numeric(full_df[col], errors='coerce')
        except:
            pass
            
    # Save to parquet
    os.makedirs('brick', exist_ok=True)
    full_df.to_parquet('brick/data.parquet', index=False)
    print(f"Saved to brick/data.parquet. Records: {len(full_df)}")
    print("Columns:", full_df.columns.tolist())

if __name__ == '__main__':
    main()
