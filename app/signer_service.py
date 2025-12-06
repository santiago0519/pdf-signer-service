import os
from datetime import datetime
import pytz
from pyhanko.sign import signers, fields
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.stamp import TextStampStyle

class PDFSignerService:
    def sign_pdf(self, pdf_path: str, p12_path: str, p12_password: str, output_path: str, 
                 reason: str, location: str, 
                 page: int, x: int, y: int, w: int, h: int):
        
        # 1. Validaciones
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"No PDF: {pdf_path}")
        if not os.path.exists(p12_path):
            raise FileNotFoundError(f"No Cert: {p12_path}")

        try:
            # 2. Cargar firmante (Certificado)
            signer = signers.SimpleSigner.load_pkcs12(
                pfx_file=p12_path,
                passphrase=p12_password.encode('utf-8')
            )
            
            # 3. Configurar el estilo visual (El "Sello")
            # --- LÓGICA DE HORA ECUADOR ---
            # Definimos la zona horaria
            zona_ecuador = pytz.timezone('America/Guayaquil')
            # Obtenemos la hora actual allá
            fecha_hora_ec = datetime.now(zona_ecuador)
            # La convertimos a texto bonito (Ej: 2023-10-27 14:30:00)
            fecha_str = fecha_hora_ec.strftime('%Y-%m-%d %H:%M:%S')
            
            # 2. Configurar el estilo visual
            # NOTA: Usamos f-string de Python para meter nuestra fecha personalizada
            # Mantenemos %(signer)s porque eso lo rellena pyHanko con el nombre del .p12
            stamp_style = TextStampStyle(
                stamp_text=f"Firmado digitalmente por:\n%(signer)s\nFecha: {fecha_str}",
                background=None,
                border_width=1
            )

            # 4. Preparar PDF para escritura
            with open(pdf_path, 'rb') as inf:
                w_pdf = IncrementalPdfFileWriter(inf)
                
                # Definir Metadatos
                meta = signers.PdfSignatureMetadata(
                    field_name='Signature1',
                    reason=reason,
                    location=location
                )
                
                # --- CAMBIO CLAVE AQUÍ ---
                # En lugar de llamar a la función signers.sign_pdf(), 
                # instanciamos la CLASE PdfSigner.
                # Aquí es donde se pasan el estilo (stamp_style) y la ubicación (new_field_spec).
                
                pdf_signer = signers.PdfSigner(
                    signature_meta=meta,
                    signer=signer,
                    stamp_style=stamp_style,        # <--- AQUÍ SE INYECTA EL ESTILO
                    new_field_spec=fields.SigFieldSpec(
                        sig_field_name='Signature1',
                        on_page=page - 1,           # Página (base 0)
                        box=(x, y, x + w, y + h)    # Coordenadas (x1, y1, x2, y2)
                    )
                )
                
                # 5. Ejecutar la firma sobre el archivo de salida
                with open(output_path, 'wb') as outf:
                    pdf_signer.sign_pdf(
                        w_pdf, 
                        output=outf
                    )
                    
            return True
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise RuntimeError(f"Error PyHanko: {str(e)}")