import pandas as pd
import os

def load_data(path: str) -> dict[str, pd.DataFrame]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Path tidak ditemukan: {path}")
    
    data_by_file = {}

    if os.path.isdir(path):
        all_files = [
            os.path.join(path, f)
            for f in os.listdir(path)
            if f.lower().endswith(('.xlsx', '.xls', '.csv'))
        ]
        if not all_files:
            raise ValueError("Tidak ada file Excel ditemukan dalam folder.")
        
        for file in all_files:
            try:
                name = os.path.basename(file)
                ext = os.path.splitext(file)[1].lower()
                if ext in ['.xls', '.xlsx']:
                    df = pd.read_excel(file)
                elif ext == '.csv':
                    df = pd.read_csv(file)
                else:
                    continue
                data_by_file[name] = df
            except Exception as e:
                print(f"Gagal membaca {file}: {e}")
        
        if not data_by_file:
            raise ValueError("Semua file gagal dimuat.")

        return data_by_file

    else:
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext in ['.xls', '.xlsx']:
                df = pd.read_excel(path)
            elif ext == '.csv':
                df = pd.read_csv(path)
            else:
                raise ValueError(f"Format file tidak didukung: {ext}")
        except Exception as e:
            raise ValueError(f"Gagal memuat file: {str(e)}")

        name = os.path.basename(path)
        return {name: df}