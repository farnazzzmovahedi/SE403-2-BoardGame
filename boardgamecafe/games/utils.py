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

       # فقط فایل‌های داخل پوشه images/
       prefix = "images/"

       for obj in bucket.objects.filter(Prefix=prefix):
           key = obj.key
           encoded_key = urllib.parse.quote(key)
           url = f"https://{bucket_name}.s3.ir-thr-at1.arvanstorage.com/{encoded_key}"
           print(f"{key} => {url}")

   except ClientError as e:
       logging.error(e)