#!/usr/bin/env python3
"""Convert HTML templates to Jinja2 format"""

import os
import re

def convert_index_html():
    """Convert index.html to Jinja2 template"""
    with open('app/templates/index.html', 'r') as f:
        content = f.read()
    
    # Add Jinja2 wrapper
    if '{% extends' not in content:
        # Remove doctype and html/head tags as they're in base.html
        content = re.sub(r'<!DOCTYPE html>\s*<html[^>]*>\s*<head>.*?</head>\s*<body>', 
                        '{% extends "base.html" %}\n\n{% block title %}Home - BitCredit Africa{% endblock %}\n\n{% block content %}',
                        content, flags=re.DOTALL)
        content = content.replace('</body>\n</html>', '{% endblock %}')
        
        # Replace onclick events with url_for
        content = content.replace('onclick="showSignIn()"', 'href="{{ url_for(\'auth.login\') }}"')
        content = content.replace('onclick="showSignUp()"', 'href="{{ url_for(\'auth.register\') }}"')
        
        # Remove modal sections
        content = re.sub(r'<!-- Sign Up Modal -->.*<!-- Sign In Modal -->.*?(?=<script)', '', content, flags=re.DOTALL)
        
    with open('app/templates/index.html', 'w') as f:
        f.write(content)
    print("✓ Converted index.html")

def convert_auth_templates():
    """Convert signin.html and signup.html"""
    for template in ['signin.html', 'signup.html']:
        path = f'app/templates/auth/{template}'
        if os.path.exists(path):
            with open(path, 'r') as f:
                content = f.read()
            
            # Add CSRF token if not present
            if 'csrf_token' not in content:
                content = content.replace('<form class="auth-page-form"', 
                    '<form class="auth-page-form" method="POST"')
                content = content.replace('<form class="auth-page-form" method="POST"',
                    '<form class="auth-page-form" method="POST">\n                    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>')
            
            # Add Jinja2 extends
            if '{% extends' not in content:
                content = '{% extends "base.html" %}\n\n{% block title %}' + \
                         ('Sign In' if 'signin' in template else 'Sign Up') + \
                         ' - BitCredit Africa{% endblock %}\n\n{% block content %}\n' + content + '\n{% endblock %}'
            
            with open(path, 'w') as f:
                f.write(content)
            print(f"✓ Converted {template}")

if __name__ == '__main__':
    convert_index_html()
    convert_auth_templates()
    print("\n✓ All template conversions complete!")
