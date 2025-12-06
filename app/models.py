from pydantic import BaseModel, Field, validator
from typing import Optional

class SignRequest(BaseModel):
    pdf_filename: str = Field(
        ..., 
        description="Nombre del archivo PDF en la carpeta data",
        example="contrato.pdf"
    )
    p12_filename: str = Field(
        ..., 
        description="Nombre del certificado .p12 en la carpeta data",
        example="firma.p12"
    )
    password: str = Field(
        ..., 
        min_length=1, 
        description="Contraseña del certificado"
    )
    output_filename: Optional[str] = Field(
        None, 
        description="Nombre deseado para el archivo firmado. Si no se envía, se genera automático."
    )
    reason: Optional[str] = Field("Firma Digital", description="Razón de la firma")
    location: Optional[str] = Field("Servidor", description="Ubicación de la firma")
    #codigo agregado actualmente
    page_number: int = Field(1, description="Número de página donde va la firma (1 es la primera)")
    
    # Coordenadas (El origen 0,0 en PDF suele ser la esquina inferior izquierda)
    x_coord: int = Field(100, description="Posición X (desde la izquierda)")
    y_coord: int = Field(100, description="Posición Y (desde abajo)")
    width: int = Field(250, description="Ancho de la caja de firma")
    height: int = Field(50, description="Alto de la caja de firma")

    @validator('pdf_filename')
    def validate_pdf(cls, v):
        if not v.lower().endswith('.pdf'):
            raise ValueError('El archivo debe ser un PDF (.pdf)')
        return v

    @validator('p12_filename')
    def validate_p12(cls, v):
        if not v.lower().endswith(('.p12', '.pfx')):
            raise ValueError('El certificado debe ser .p12 o .pfx')
        return v

class SignResponse(BaseModel):
    status: str
    message: str
    original_file: str
    signed_file: str