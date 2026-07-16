import ldap3
from ldap3 import Server, Connection, SAFE_SYNC, ALL
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

LDAP_SERVER = os.getenv('LDAP_SERVER', 'ldaps://example.com')
LDAP_USER = os.getenv('LDAP_USER', 'cn=readonly,dc=example,dc=com')
LDAP_PASSWORD = os.getenv('LDAP_PASSWORD', 'securepassword')
BASE_DN = 'dc=example,dc=com'

def find_user(username: str):
    if not username.isalnum():
        logger.warning("Invalid username input detected.")
        return None

    try:
        server = Server(LDAP_SERVER, get_info=ALL)
        conn = Connection(server, user=LDAP_USER, password=LDAP_PASSWORD, client_strategy=SAFE_SYNC, auto_bind=True)
        
        search_filter = f'(uid={ldap3.utils.conv.escape_filter_chars(username)})'
        conn.search(search_base=BASE_DN, search_filter=search_filter, attributes=['cn', 'mail'])

        if conn.entries:
            user_info = conn.entries[0]
            logger.info("User found: %s", user_info)
            return {
                'cn': user_info.cn.value,
                'mail': user_info.mail.value
            }
        else:
            logger.info("User not found.")
            return None

    except ldap3.LDAPException as e:
        logger.error("LDAP error occurred: %s", e)
        return None
    finally:
        if conn:
            conn.unbind()