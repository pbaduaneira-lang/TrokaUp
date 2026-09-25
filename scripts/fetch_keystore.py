import urllib.request
import json
import base64
import os

token = '_Vf-gQya7Ri0FwUbQwTcNQruXV27uj0hED5yWdK4'
project_id = 'c034a9d3-bdc5-4116-8a7e-1d07aed5bce0'

query = """
query GetAndroidAppCredentials($appId: String!) {
  app {
    byId(appId: $appId) {
      id
      androidAppCredentials {
        id
        androidKeystore {
          id
          keystore
          keystorePassword
          keyAlias
          keyPassword
          type
        }
      }
    }
  }
}
"""

req_data = json.dumps({
    'query': query,
    'variables': {'appId': project_id}
}).encode('utf-8')

req = urllib.request.Request(
    'https://api.expo.dev/graphql',
    data=req_data,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {token}'
    }
)

try:
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode('utf-8'))
        creds = result.get('data', {}).get('app', {}).get('byId', {}).get('androidAppCredentials', [])
        print(f"Total androidAppCredentials entries: {len(creds)}")
        for c in creds:
            ks = c.get('androidKeystore')
            if ks:
                ks_b64 = ks.get('keystore')
                ks_pass = ks.get('keystorePassword')
                k_alias = ks.get('keyAlias')
                k_pass = ks.get('keyPassword')
                print(f"Found Keystore! Alias: {k_alias}")
                
                raw_bytes = base64.b64decode(ks_b64)
                os.makedirs('android/app', exist_ok=True)
                with open('android/app/release.jks', 'wb') as f:
                    f.write(raw_bytes)
                print(f"Saved android/app/release.jks ({len(raw_bytes)} bytes)")
                
                with open('android/keystore.properties', 'w') as f:
                    f.write(f"RELEASE_STORE_FILE=release.jks\n")
                    f.write(f"RELEASE_STORE_PASSWORD={ks_pass}\n")
                    f.write(f"RELEASE_KEY_ALIAS={k_alias}\n")
                    f.write(f"RELEASE_KEY_PASSWORD={k_pass}\n")
                print("Saved android/keystore.properties successfully!")
except Exception as e:
    print('Error:', e)
