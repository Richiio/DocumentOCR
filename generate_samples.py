"""Generate sample documents for testing and benchmarking."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json


def create_sample_invoice():
    """Create a sample invoice image for testing."""
    img = Image.new('RGB', (800, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    # Sample invoice content
    invoice_text = """INVOICE

Invoice #: INV-2024-001234
Date: January 15, 2024

Bill To:
John Smith
123 Main Street
New York, NY 10001
john.smith@company.com
Phone: +1-555-123-4567

From:
Acme Corporation
456 Business Ave
Los Angeles, CA 90001
Tel: +1-555-987-6543

Items:
1. Professional Services: $1,200.00
2. Consulting Hours: $800.00
3. Software License: $500.00

Subtotal: $2,500.00
Tax (8%): $200.00
TOTAL: $2,700.00

Payment Due Date: February 15, 2024
Tax ID: 12-3456789

Thank you for your business!"""
    
    draw.text((30, 30), invoice_text, fill='black')
    
    output_path = Path("sample_documents/invoice_sample.jpg")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, quality=95)
    print(f"Created: {output_path}")
    
    return output_path


def create_sample_receipt():
    """Create a sample receipt image."""
    img = Image.new('RGB', (400, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    receipt_text = """RECEIPT

Store: Shop & Save #12345
Address: 789 Oak Lane, Chicago, IL 60601
Phone: +1-555-111-2222

Date: 01/20/2024
Time: 2:45 PM
Cashier: Maria

Items:
Milk 2L         $3.99
Bread           $2.49
Eggs Dozen      $4.50
Cheese          $5.99
Coffee Beans    $8.99

Subtotal:      $25.96
Tax:           $2.08
Total:         $28.04

Payment: CREDIT CARD
VISA ****1234
Receipt #: REC-2024-45678
Order #: ORD-2024-45678

Thank you for shopping with us!
Visit us online: www.shopandsave.com"""
    
    draw.text((15, 15), receipt_text, fill='black')
    
    output_path = Path("sample_documents/receipt_sample.jpg")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, quality=95)
    print(f"Created: {output_path}")
    
    return output_path


def create_sample_document():
    """Create a sample business document."""
    img = Image.new('RGB', (850, 1100), color='white')
    draw = ImageDraw.Draw(img)
    
    document_text = """PURCHASE ORDER

PO Number: PO-2024-009876
Issue Date: January 10, 2024
Required Delivery Date: February 10, 2024

FROM:
ABC Manufacturing Company
1000 Industrial Way
Detroit, MI 48201
Contact: Robert Johnson
Email: robert.johnson@abcmfg.com
Phone: +1-313-555-0123

TO:
XYZ Supplies Inc.
2000 Commerce Street
Houston, TX 77001
Attention: Sales Department

ITEMS:

Description                    Qty   Unit Price   Total
Industrial Components         100   $25.00     $2,500.00
Fasteners & Hardware         500   $1.50      $750.00
Protective Equipment          50   $15.00     $750.00
Packaging Materials          200   $0.50      $100.00

Subtotal                                      $4,100.00
Shipping                                      $150.00
Tax (5%)                                      $212.50
TOTAL AMOUNT DUE                            $4,462.50

Payment Terms: Net 30
Account Number: ACC-987654
Tax ID: 38-1234567

Authorized By: Robert Johnson
Date: 01/10/2024"""
    
    draw.text((30, 30), document_text, fill='black')
    
    output_path = Path("sample_documents/po_sample.jpg")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, quality=95)
    print(f"Created: {output_path}")
    
    return output_path


def create_ground_truth_data():
    """Create ground truth data for benchmarking."""
    ground_truth = {
        "invoice_sample.jpg": {
            "expected_text_keywords": [
                "invoice", "inv-2024-001234", "john smith", "2700.00", "acme corporation"
            ],
            "expected_fields": {
                "invoice_number": "INV-2024-001234",
                "date": "2024-01-15",
                "customer_name": "John Smith",
                "company_name": "Acme Corporation",
                "email": "john.smith@company.com",
                "phone": "+1-555-123-4567",
                "amount": "2700.00",
                "tax_id": "12-3456789",
                "address": "123 Main Street",
                "zip_code": "10001"
            }
        },
        "receipt_sample.jpg": {
            "expected_text_keywords": [
                "receipt", "shop save", "28.04", "maria", "visa"
            ],
            "expected_fields": {
                "company_name": "Shop & Save #12345",
                "date": "2024-01-20",
                "amount": "28.04",
                "phone": "+1-555-111-2222",
                "address": "789 Oak Lane",
                "zip_code": "60601"
            }
        },
        "po_sample.jpg": {
            "expected_text_keywords": [
                "purchase order", "po-2024-009876", "abc manufacturing", "4462.50"
            ],
            "expected_fields": {
                "company_name": "ABC Manufacturing Company",
                "date": "2024-01-10",
                "amount": "4462.50",
                "phone": "+1-313-555-0123",
                "email": "robert.johnson@abcmfg.com",
                "tax_id": "38-1234567"
            }
        }
    }
    
    output_path = Path("benchmarks/ground_truth.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(ground_truth, f, indent=2)
    
    print(f"Created: {output_path}")
    return output_path


if __name__ == "__main__":
    print("Generating sample documents for testing...\n")
    
    create_sample_invoice()
    create_sample_receipt()
    create_sample_document()
    create_ground_truth_data()
    
    print("\nSample documents created successfully!")
    print("\nFiles created:")
    print("  - sample_documents/invoice_sample.jpg")
    print("  - sample_documents/receipt_sample.jpg")
    print("  - sample_documents/po_sample.jpg")
    print("  - benchmarks/ground_truth.json")
    print("\nYou can now run the pipeline on these documents!")
