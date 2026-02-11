from flask import Flask, request, jsonify
import os
from dotenv import load_dotenv
import base64
import requests

load_dotenv()

app = Flask(__name__)

PORT = int(os.environ.get('PORT', 3000))
PAY_TO_ADDRESS = os.environ.get('PAYMENT_RECIPIENT_ADDRESS')
FACILITATOR_URL = os.environ.get('FACILITATOR_URL', 'http://localhost:3001')

USDC_ASSET = '0x69091fbab5f7d635ee7ac5098cf0c1efbe31d68fec0f2cd565e8d168daf52832'
NETWORK = 'aptos:2'
PRICE_ATOMIC = '10000'


@app.route('/weather', methods=['POST'])
def weather():
    request_url = request.url
    payment_signature = request.headers.get('PAYMENT-SIGNATURE')

    if not payment_signature:
        payment_required = {
            'x402Version': 2,
            'error': 'PAYMENT-SIGNATURE header is required',
            'resource': {
                'url': request_url,
                'description': '{{name}} - Weather API',
                'mimeType': 'application/json'
            },
            'accepts': [
                {
                    'scheme': 'exact',
                    'network': NETWORK,
                    'amount': PRICE_ATOMIC,
                    'asset': USDC_ASSET,
                    'payTo': PAY_TO_ADDRESS,
                    'maxTimeoutSeconds': 60,
                    'extra': {'sponsored': True}
                }
            ]
        }

        payment_required_b64 = base64.b64encode(
            json.dumps(payment_required).encode()
        ).decode()
        
        response = jsonify({'error': 'Payment required', 'x402Version': 2})
        response.status_code = 402
        response.headers['PAYMENT-REQUIRED'] = payment_required_b64
        return response

    try:
        payment_payload = json.loads(
            base64.b64decode(payment_signature).decode('utf-8')
        )

        # Verify payment
        verify_response = requests.post(
            f'{FACILITATOR_URL}/verify',
            json={
                'paymentPayload': payment_payload,
                'paymentRequirements': {
                    'scheme': 'exact',
                    'network': NETWORK,
                    'amount': PRICE_ATOMIC,
                    'asset': USDC_ASSET,
                    'payTo': PAY_TO_ADDRESS,
                    'maxTimeoutSeconds': 60,
                    'extra': {'sponsored': True}
                }
            }
        )

        verify_result = verify_response.json()

        if not verify_result.get('isValid'):
            return jsonify({'error': 'Payment verification failed'}), 402

        # Settle payment
        settle_response = requests.post(
            f'{FACILITATOR_URL}/settle',
            json={
                'paymentPayload': payment_payload,
                'paymentRequirements': {
                    'scheme': 'exact',
                    'network': NETWORK,
                    'amount': PRICE_ATOMIC,
                    'asset': USDC_ASSET,
                    'payTo': PAY_TO_ADDRESS,
                    'maxTimeoutSeconds': 60,
                    'extra': {'sponsored': True}
                }
            }
        )

        settle_result = settle_response.json()

        weather_data = {
            'temperature': 72,
            'condition': 'sunny',
            'location': 'San Francisco'
        }

        settlement_response = {
            'success': True,
            'transaction': settle_result.get('transaction'),
            'network': NETWORK
        }

        payment_response_b64 = base64.b64encode(
            json.dumps(settlement_response).encode()
        ).decode()

        response = jsonify(weather_data)
        response.headers['PAYMENT-RESPONSE'] = payment_response_b64
        return response

    except Exception as error:
        print(f'Error: {error}')
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'facilitator': FACILITATOR_URL})


import json

if __name__ == '__main__':
    if not PAY_TO_ADDRESS:
        print('ERROR: PAYMENT_RECIPIENT_ADDRESS required')
        exit(1)

    print(f'{{name}} server running on port {PORT}')
    app.run(host='0.0.0.0', port=PORT)
