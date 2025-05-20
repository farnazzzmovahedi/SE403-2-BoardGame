import os
import django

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

       for obj in bucket.objects.all():
           logging.info(f"object_name: {obj.key}, last_modified: {obj.last_modified}")

   except ClientError as e:
       logging.error(e)