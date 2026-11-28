import os
import django
from decimal import Decimal
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'it_services.settings')
django.setup()

from django.conf import settings
from django.core.files import File
from services.models import Service

def create_sample_image(filename, title, bg_color=(37, 99, 235), text_color=(255, 255, 255)):
    """Generate a clean branded banner image for sample services."""
    media_dir = settings.MEDIA_ROOT / 'services'
    media_dir.mkdir(parents=True, exist_ok=True)
    file_path = media_dir / filename

    img = Image.new('RGB', (800, 450), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Draw geometric background decorations
    draw.rectangle([0, 400, 800, 450], fill=(20, 20, 30))
    draw.polygon([(0, 0), (250, 0), (0, 250)], fill=(bg_color[0]+20, bg_color[1]+20, min(255, bg_color[2]+30)))
    draw.polygon([(800, 450), (600, 450), (800, 250)], fill=(max(0, bg_color[0]-25), max(0, bg_color[1]-25), max(0, bg_color[2]-25)))

    # Draw label text
    draw.text((40, 200), title, fill=text_color)
    draw.text((40, 260), "360 IT Hub Managed Services", fill=(200, 220, 255))

    img.save(file_path, 'JPEG', quality=90)
    return f'services/{filename}'

def seed_services():
    services_data = [
        {
            'name': 'Cloud Infrastructure & DevOps Migration',
            'package': 'Enterprise',
            'payment_terms': 'Monthly',
            'price': Decimal('15000.00'),
            'tax_percentage': Decimal('18.00'),
            'active': True,
            'image_file': 'cloud_infra.jpg',
            'image_title': 'Cloud DevOps Migration',
            'bg_color': (30, 64, 175),
            'description': 'End-to-end multi-cloud architecture setup (AWS, Azure, GCP), automated CI/CD pipeline implementation with Docker and Kubernetes, 99.99% uptime guarantee, and round-the-clock proactive infrastructure monitoring.'
        },
        {
            'name': 'Enterprise Cybersecurity & Threat Audit',
            'package': 'Premium',
            'payment_terms': 'Quarterly',
            'price': Decimal('28500.00'),
            'tax_percentage': Decimal('18.00'),
            'active': True,
            'image_file': 'cybersecurity.jpg',
            'image_title': 'Enterprise Cybersecurity Audit',
            'bg_color': (153, 27, 27),
            'description': 'Comprehensive Vulnerability Assessment and Penetration Testing (VAPT), compliance hardening (ISO 27001, SOC 2), endpoint detection, zero-trust network configuration, and simulated phishing assessments.'
        },
        {
            'name': '24/7 Managed IT Helpdesk & Remote Support',
            'package': 'Standard',
            'payment_terms': 'Monthly',
            'price': Decimal('8999.00'),
            'tax_percentage': Decimal('18.00'),
            'active': True,
            'image_file': 'it_helpdesk.jpg',
            'image_title': '24/7 Managed IT Helpdesk',
            'bg_color': (13, 148, 136),
            'description': 'Dedicated tier-1 and tier-2 IT helpdesk for employee onboarding, workstation security, remote desktop troubleshooting, software license compliance, and SLA response time under 15 minutes.'
        },
        {
            'name': 'Full-Stack Web & Mobile App Development',
            'package': 'Professional',
            'payment_terms': 'One-Time',
            'price': Decimal('49999.00'),
            'tax_percentage': Decimal('18.00'),
            'active': True,
            'image_file': 'web_dev.jpg',
            'image_title': 'Custom Web & Mobile Development',
            'bg_color': (88, 28, 135),
            'description': 'Full-lifecycle software engineering delivering responsive web portals, REST & GraphQL APIs, progressive web apps, and enterprise mobile applications with clean architecture and automated test suites.'
        },
        {
            'name': 'Database Performance Tuning & DR Recovery',
            'package': 'Standard',
            'payment_terms': 'Quarterly',
            'price': Decimal('12500.00'),
            'tax_percentage': Decimal('18.00'),
            'active': False,  # INACTIVE: Specifically set to test Active/Inactive home page visibility requirement!
            'image_file': 'database_dr.jpg',
            'image_title': 'Database Disaster Recovery (Inactive)',
            'bg_color': (71, 85, 105),
            'description': 'High-availability PostgreSQL/MySQL/Oracle cluster maintenance, automated offsite snapshot backups, point-in-time recovery testing, and indexing query optimizations. (Currently Inactive to test toggle).'
        },
        {
            'name': 'Enterprise AI & Automation Suite',
            'package': 'Enterprise',
            'payment_terms': 'Monthly',
            'price': Decimal('32000.00'),
            'tax_percentage': Decimal('18.00'),
            'active': True,
            'image_file': 'ai_automation.jpg',
            'image_title': 'Enterprise AI & Automation',
            'bg_color': (5, 150, 105),
            'description': 'Custom LLM integration, intelligent document processing pipelines, automated business workflow orchestration, and generative AI copilot implementations tailored to your enterprise data.'
        }
    ]

    for data in services_data:
        image_rel_path = create_sample_image(
            filename=data['image_file'],
            title=data['image_title'],
            bg_color=data['bg_color']
        )

        service, created = Service.objects.update_or_create(
            name=data['name'],
            defaults={
                'package': data['package'],
                'payment_terms': data['payment_terms'],
                'price': data['price'],
                'tax_percentage': data['tax_percentage'],
                'active': data['active'],
                'image': image_rel_path,
                'description': data['description'],
            }
        )
        status_str = "ACTIVE (Visible on Home)" if service.active else "INACTIVE (Hidden from Home)"
        print(f"Service '{service.name}' - {status_str} (Total: ₹{service.total_price})")

if __name__ == '__main__':
    seed_services()
