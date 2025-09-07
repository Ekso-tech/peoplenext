import frappe
import hashlib
import base64


hash_secret = None

def generate_hash_token(document_type, document_name, expiry_time):
	"""
	Generate a hash token for a document
	:param document_type: str
	:param document_name: str
	:param expiry_time: int in minutes
	:return: str
	"""
	get_hash_key()
	expiry_date = frappe.utils.add_to_date(frappe.utils.datetime.datetime.utcnow(), minutes=expiry_time).strftime("%Y-%m-%d %H:%M:%S")
	
	token_to_hash = f"{document_type}|{document_name}|{expiry_date}|{hash_secret}"
	hash_token = hashlib.sha256(token_to_hash.encode()).hexdigest()
	short_hash_token = hash_token[:16]

	final_token = f"{short_hash_token}|{document_type}|{document_name}|{expiry_date}"
	
	return base64.urlsafe_b64encode(final_token.encode()).decode()


def get_hash_key():
	global hash_secret
	if not hash_secret:
		print(f"Fetching from Local Conf")
		hash_secret = frappe.local.conf.hash_secret
	return hash_secret


def validate_hash(offer_id, secret_hash):
	pass