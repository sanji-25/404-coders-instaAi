import os
import zipfile

def zip_project(source_dir, output_filename):
    print(f"Creating zip file: {output_filename}")
    
    # Exclude these directories to keep the zip size manageable
    exclude_dirs = {'.git', 'node_modules', '__pycache__', 'venv', 'env', '.vscode', '.emergent'}
    
    with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source_dir):
            # Modify dirs in-place to skip excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                # Do not zip the output file itself
                if file == os.path.basename(output_filename) or file.endswith('.zip'):
                    continue
                
                file_path = os.path.join(root, file)
                # Ensure the paths in the zip are relative to source_dir
                arcname = os.path.relpath(file_path, source_dir)
                zipf.write(file_path, arcname)
                
    print(f"Successfully created {output_filename}")

if __name__ == "__main__":
    source = r"c:\Users\jmsar\Downloads\instaai-main\instaai-main"
    output = r"c:\Users\jmsar\Downloads\instaai-main\instaai-updated-project.zip"
    zip_project(source, output)
