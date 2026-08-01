##here 1st we will read the pdf and create chunks
import os
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP, PDF_FOLDER
import pdfplumber

def create_chunks(
        text : str, source :str,
        page : int,
        chunk_size : int = CHUNK_SIZE,
        overlap :int = CHUNK_OVERLAP
)-> list:
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk_text = text[start:end]

        chunks.append(                  ##isme chunks store honge with page , chunk_text, and source
            {
                "text" : chunk_text,
                "source" : source,
                "page" : page
            }
        )

        start = end - overlap

    return chunks


def load_pdfs(folder_path : str = PDF_FOLDER) -> list:
    ##isme saare chunks list me store honge
    all_chunks = []

    ##step 1 - saari files check karo from the folder
    for filename in os.listdir(folder_path):
        ##step 2 - from the given path we will take only pdf files
        if filename.endswith(".pdf"):
            print(f"Loading : {filename}")
            ##step 3 have to create full path with filename if we use os.listdir then to iss folder path pe vo saari files print kar dega list me
            # like ["health_insurance.pdf", "motor_insurance.pdf", "irdai_guidelines.pdf"]
            # therefore we will have to create path with file as pdfplumber accepts full path with file name
            # as if we write pdfplumber.open("health_insurance.pdf") then it will not work it needs full path plus file name
            pdf_path = os.path.join(folder_path, filename)

            ##now next step will be open the pdf and for every page loop have to run
            ##isme with use karenge as if we are using  pdfplumber.open without with then vo open to hoga par kaam hone par close nahi hota hai
            with pdfplumber.open(pdf_path) as pdf:
                for page_num , page in enumerate(pdf.pages):
                    ##from every page text nikalo/ every page text extract
                    text = page.extract_text()

                    if text: ##blank text ho to unn pages ko skip karo don't add that
                        ##now create chunks
                        chunks = create_chunks(
                            text= text,
                            source=filename,
                            page=page_num + 1 ##one problem that here page_num starting from 0 but in real world it starts from 1
                        )
                        all_chunks.extend(chunks) ##harr page ke chunks ko ek flat list me store karega

    print(f"Total_chunks : {len(all_chunks)}")
    return all_chunks
