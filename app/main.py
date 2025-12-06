import os
from fastapi import FastAPI, HTTPException
from app.models import SignRequest, SignResponse
from app.signer_service import PDFSignerService

app = FastAPI(title="PDF Signing Microservice", version="1.1.0")
signer_service = PDFSignerService()

# --- DEFINICIÓN DE RUTAS DENTRO DEL CONTENEDOR ---
# Estas deben coincidir con lo que pusimos en el Dockerfile y docker-compose
DIR_INPUT_PDFS = "/app/input_pdfs"
DIR_CERTS = "/app/certificates"
DIR_OUTPUT = "/app/signed_docs"

@app.post("/sign-pdf", response_model=SignResponse)
def sign_document_endpoint(request: SignRequest):
    
    # 1. Construimos las rutas absolutas basadas en las carpetas separadas
    # Nota: request.pdf_filename solo debe traer el nombre "archivo.pdf", sin rutas.
    input_pdf_path = os.path.join(DIR_INPUT_PDFS, request.pdf_filename)
    p12_path = os.path.join(DIR_CERTS, request.p12_filename)
    
    # 2. Lógica para el nombre de salida
    if request.output_filename:
        output_name = request.output_filename
    else:
        base_name, ext = os.path.splitext(request.pdf_filename)
        output_name = f"{base_name}_signed{ext}"
        
    # El archivo de salida va a la carpeta de salida
    output_pdf_path = os.path.join(DIR_OUTPUT, output_name)

    # 3. Validaciones preventivas de existencia antes de llamar al servicio
    if not os.path.isfile(input_pdf_path):
        raise HTTPException(
            status_code=404, 
            detail=f"El archivo PDF '{request.pdf_filename}' no se encuentra en la carpeta de entrada (/pdfs)."
        )
    
    if not os.path.isfile(p12_path):
        raise HTTPException(
            status_code=404, 
            detail=f"El certificado '{request.p12_filename}' no se encuentra en la carpeta de certificados (/certs)."
        )

    try:
        # LLAMADA ACTUALIZADA CON COORDENADAS
        signer_service.sign_pdf(
            pdf_path=input_pdf_path,
            p12_path=p12_path,
            p12_password=request.password,
            output_path=output_pdf_path,
            reason=request.reason,
            location=request.location,
            # Nuevos parámetros visuales
            page=request.page_number,
            x=request.x_coord,
            y=request.y_coord,
            w=request.width,
            h=request.height
        )
        
        return SignResponse(
            status="success",
            message="Documento firmado visualmente.",
            original_file=request.pdf_filename,
            signed_file=output_name
        )

    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inesperado: {str(e)}")