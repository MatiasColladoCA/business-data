import os
import shutil
import kagglehub

def main():
    dest_dir = "data/raw_olist"
    os.makedirs(dest_dir, exist_ok=True)
    
    print("Descargando Olist dataset a través de kagglehub...")
    path = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
    
    print(f"Copiando archivos desde {path} hacia {dest_dir}...")
    for file_name in os.listdir(path):
        if file_name.endswith('.csv'):
            src_file = os.path.join(path, file_name)
            dest_file = os.path.join(dest_dir, file_name)
            if os.path.exists(dest_file):
                print(f"Saltando: {file_name} ya existe en el directorio de destino.")
            else:
                shutil.copy2(src_file, dest_file)
                print(f"Copiado: {file_name}")
            
    print("¡Descarga de datos crudos (Raw) finalizada con éxito!")

if __name__ == "__main__":
    main()
