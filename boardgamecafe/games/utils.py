import os
import urllib.parse
import logging
import boto3
from botocore.exceptions import ClientError
from django.conf import settings
from games.models import Game

# Configure logging
logging.basicConfig(level=logging.INFO)

# --- Get an S3 resource object
def get_s3_resource():
    try:
        return boto3.resource(
            's3',
            endpoint_url=settings.AWS_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
    except Exception as e:
        logging.error(f"❌ Failed to connect to S3: {e}")
        return None

# --- Upload a file to S3
def upload_file_to_s3(file_path, object_key, bucket_name=None):
    """
    Uploads a local file to the specified S3 bucket and key.
    """
    s3 = get_s3_resource()
    if not s3:
        return False

    bucket_name = bucket_name or settings.BUCKET_NAME
    bucket = s3.Bucket(bucket_name)

    try:
        with open(file_path, "rb") as file:
            bucket.put_object(
                ACL='public-read',  # Use 'public-read' if needed
                Body=file,
                Key=object_key
            )
        logging.info(f"✅ Uploaded '{object_key}' to bucket '{bucket_name}'")
        return True
    except ClientError as e:
        logging.error(f"❌ Upload failed: {e}")
        return False

# --- Generate a public URL for an object
def generate_file_url(object_key, bucket_name=None):
    """
    Generates a full public URL for a given object key.
    """
    bucket_name = bucket_name or settings.BUCKET_NAME
    encoded_key = urllib.parse.quote(object_key)
    return f"https://{bucket_name}.s3.ir-thr-at1.arvanstorage.com/{encoded_key}"

# --- Sync image URLs from S3 to Game models
def sync_game_images_from_s3(prefix='images/'):
    """
    Loops through all image files in S3 and updates the corresponding Game.image_url fields.
    """
    s3 = get_s3_resource()
    if not s3:
        return

    try:
        bucket = s3.Bucket(settings.BUCKET_NAME)

        for obj in bucket.objects.filter(Prefix=prefix):
            key = obj.key  # e.g., images/Catan.jpg
            filename = os.path.basename(key)  # Catan.jpg
            game_name, _ = os.path.splitext(filename)  # Catan

            url = generate_file_url(key)

            try:
                game = Game.objects.get(name=game_name)
                game.image_url = url
                game.save()
                logging.info(f"✅ Updated image_url for '{game_name}'")
            except Game.DoesNotExist:
                logging.warning(f"⚠️ Game not found: {game_name}")
            except Exception as e:
                logging.error(f"❌ Error updating '{game_name}': {e}")

    except ClientError as e:
        logging.error(f"❌ S3 error: {e}")


# --- Update a game's image_url using a direct URL
def update_game_image_url(game_name, image_url):
    """
    Updates the image_url of a specific Game instance based on its name.

    Args:
        game_name (str): The name of the game to update.
        image_url (str): The image URL to assign to the game.

    Returns:
        bool: True if update is successful, False otherwise.
    """
    try:
        game = Game.objects.get(name=game_name)
        game.image_url = image_url
        game.save()
        logging.info(f"✅ Image URL updated for game '{game_name}'")
        return True
    except Game.DoesNotExist:
        logging.warning(f"⚠️ Game not found: {game_name}")
    except Exception as e:
        logging.error(f"❌ Failed to update image_url for '{game_name}': {e}")

    return False
