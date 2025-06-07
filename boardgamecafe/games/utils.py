import os
import django
import urllib.parse

# تنظیم محیط Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boardgamecafe.settings')
django.setup()

import boto3
import logging
from botocore.exceptions import ClientError
from django.conf import settings
from games.models import Game  # ایمپورت مدل بازی

# Configure logging
logging.basicConfig(level=logging.INFO)

try:
    # S3 resource
    s3_resource = boto3.resource(
        's3',
        endpoint_url=settings.AWS_ENDPOINT_URL,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
    )

except Exception as exc:
    logging.error(exc)
else:
    try:
        bucket_name = settings.BUCKET_NAME
        bucket = s3_resource.Bucket(bucket_name)

        prefix = "images/"  # فقط فایل‌هایی که داخل پوشه images هستن

        for obj in bucket.objects.filter(Prefix=prefix):
            key = obj.key  # مثال: images/7 Wonders Duel.jpg
            filename = os.path.basename(key)  # فقط اسم فایل: 7 Wonders Duel.jpg
            game_name, _ = os.path.splitext(filename)  # حذف .jpg از آخر

            # ساخت URL
            encoded_key = urllib.parse.quote(key)
            url = f"https://{bucket_name}.s3.ir-thr-at1.arvanstorage.com/{encoded_key}"

            # جستجو در دیتابیس
            try:
                game = Game.objects.get(name=game_name)
                game.image_url = url
                game.save()
                logging.info(f"✅ Updated image_url for '{game_name}'")
            except Game.DoesNotExist:
                logging.warning(f"⚠️ Game not found for: {game_name}")
            except Exception as e:
                logging.error(f"❌ Error updating '{game_name}': {e}")

    except ClientError as e:
        logging.error(e)
