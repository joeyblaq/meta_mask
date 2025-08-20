import qrcode
import hashlib
import os
import uuid
from typing import Optional
from PIL import Image
from app.core.config import settings

class QRService:
    def __init__(self):
        self.storage_path = settings.QR_CODE_STORAGE_PATH
        os.makedirs(self.storage_path, exist_ok=True)
    
    def generate_qr_code_hash(self, product_data: dict) -> str:
        """Generating a unique hash for QR code based on product data."""
        data_string = f"{product_data.get('product_name', '')}{product_data.get('batch_number', '')}{product_data.get('manufacturing_date', '')}{uuid.uuid4()}"
        
        #  SHA-256 hash
        hash_object = hashlib.sha256(data_string.encode())
        return hash_object.hexdigest()
    
    def create_qr_code(self, data: str, filename: Optional[str] = None) -> tuple[str, str]:
        """Create QR code image and return file path and hash."""
        try:
            # QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
         
            img = qr.make_image(fill_color="black", back_color="white")
            
          
            if not filename:
                filename = f"qr_{uuid.uuid4().hex}.png"
            
         
            file_path = os.path.join(self.storage_path, filename)
            img.save(file_path)
            
            return file_path, data
            
        except Exception as e:
            print(f"Error creating QR code: {e}")
            raise
    
    def create_product_qr_code(self, product_data: dict) -> tuple[str, str, str]:
        """Create QR code for a product and return file path, hash, and QR data."""
        try:
            # Generating QR code hash
            qr_hash = self.generate_qr_code_hash(product_data)
            
            # Create QR code data
            qr_data = {
                "product_id": product_data.get("id"),
                "product_name": product_data.get("product_name"),
                "batch_number": product_data.get("batch_number"),
                "qr_hash": qr_hash,
                "timestamp": product_data.get("created_at")
            }
            
            # Converting to JSON string
            import json
            qr_data_string = json.dumps(qr_data)
            
            # Generatin filename
            filename = f"product_{product_data.get('id', 'unknown')}_{qr_hash[:8]}.png"
            
            # Creating QR code image
            file_path, _ = self.create_qr_code(qr_data_string, filename)
            
            return file_path, qr_hash, qr_data_string
            
        except Exception as e:
            print(f"Error creating product QR code: {e}")
            raise
    
    def read_qr_code(self, image_path: str) -> Optional[str]:
        """Read QR code from image file."""
        try:
            
            from pyzbar.pyzbar import decode
            from PIL import Image
            
            # Open image
            img = Image.open(image_path)
            
            # Decode QR code
            decoded_objects = decode(img)
            
            if decoded_objects:
                return decoded_objects[0].data.decode('utf-8')
            else:
                return None
                
        except ImportError:
            print("pyzbar not installed. Install with: pip install pyzbar")
            return None
        except Exception as e:
            print(f"Error reading QR code: {e}")
            return None
    
    def validate_qr_code(self, qr_data: str) -> dict:
        """Validate QR code data and return parsed information."""
        try:
            import json
            
            # Parsing QR data
            data = json.loads(qr_data)
            
            # Validatin required fields
            required_fields = ["product_id", "product_name", "batch_number", "qr_hash"]
            for field in required_fields:
                if field not in data:
                    return {
                        "valid": False,
                        "error": f"Missing required field: {field}"
                    }
            
            return {
                "valid": True,
                "data": data
            }
            
        except json.JSONDecodeError:
            return {
                "valid": False,
                "error": "Invalid JSON format"
            }
        except Exception as e:
            return {
                "valid": False,
                "error": str(e)
            }
    
    def delete_qr_code(self, file_path: str) -> bool:
        """Delete QR code file."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"Error deleting QR code: {e}")
            return False
    
    def get_qr_code_url(self, file_path: str) -> str:
        """Get URL for QR code file."""
        # we gonna configure this well when we are about to push to prod
        # For now lets return the relative path
        return f"/static/qr_codes/{os.path.basename(file_path)}"
    
    def list_qr_codes(self) -> list:
        """List all QR code files in storage."""
        try:
            files = []
            for filename in os.listdir(self.storage_path):
                if filename.endswith('.png'):
                    file_path = os.path.join(self.storage_path, filename)
                    files.append({
                        "filename": filename,
                        "path": file_path,
                        "size": os.path.getsize(file_path),
                        "created": os.path.getctime(file_path)
                    })
            return files
        except Exception as e:
            print(f"Error listing QR codes: {e}")
            return []
