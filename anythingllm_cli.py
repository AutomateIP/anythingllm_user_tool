#!/usr/bin/env python3
"""
AnythingLLM CLI Tool
A command-line interface for interacting with the AnythingLLM API.
"""

import argparse
import csv
import os
import sys
import requests
from dotenv import load_dotenv


class AnythingLLMClient:
    """Client for interacting with the AnythingLLM API."""
    
    def __init__(self, base_url=None, bearer_token=None):
        """
        Initialize the AnythingLLM client.
        
        Args:
            base_url: Base URL for the AnythingLLM API (default: http://localhost:3001)
            bearer_token: Bearer token for authentication
        """
        self.base_url = base_url or os.getenv('ANYTHINGLLM_BASE_URL', 'http://localhost:3001')
        self.bearer_token = bearer_token or os.getenv('ANYTHINGLLM_BEARER_TOKEN')
        
        if not self.bearer_token:
            raise ValueError("Bearer token not found. Please set ANYTHINGLLM_BEARER_TOKEN in .env file")
        
        self.headers = {
            'Authorization': f'Bearer {self.bearer_token}',
            'Content-Type': 'application/json'
        }
    
    def list_users(self):
        """
        List all users in the AnythingLLM instance.
        
        Returns:
            dict: Response containing list of users
        """
        url = f"{self.base_url}/api/v1/admin/users"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching users: {e}", file=sys.stderr)
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}", file=sys.stderr)
            sys.exit(1)
    
    def create_user(self, username, password, role='default'):
        """
        Create a new user directly.
        
        Args:
            username: Username for the new user
            password: Password for the new user
            role: User role ('default' or 'admin')
            
        Returns:
            dict: Response containing user details
        """
        url = f"{self.base_url}/api/v1/admin/users/new"
        
        payload = {
            'username': username,
            'password': password,
            'role': role
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error creating user: {e}", file=sys.stderr)
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}", file=sys.stderr)
            return None


def main():
    """Main entry point for the CLI."""
    # Load environment variables from .env file
    load_dotenv()
    
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description='AnythingLLM CLI Tool - Interact with AnythingLLM API',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Add arguments
    parser.add_argument(
        '--list-users',
        action='store_true',
        help='List all users in the AnythingLLM instance'
    )
    
    parser.add_argument(
        '--add-users',
        type=str,
        metavar='CSV_FILE',
        help='Create users from a CSV file (columns: name, email)'
    )
    
    parser.add_argument(
        '--base-url',
        type=str,
        help='Base URL for the AnythingLLM API (default: http://localhost:3001)'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # If no arguments provided, show help
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)
    
    try:
        # Initialize client
        client = AnythingLLMClient(base_url=args.base_url)
        
        # Execute requested action
        if args.list_users:
            result = client.list_users()
            
            # Pretty print the results
            if 'users' in result:
                users = result['users']
                print(f"\nFound {len(users)} user(s):\n")
                print(f"{'Username':<20} {'Role':<15}")
                print("-" * 35)
                for user in users:
                    username = user.get('username', 'N/A')
                    role = user.get('role', 'N/A')
                    print(f"{username:<20} {role:<15}")
            else:
                print("No users found or unexpected response format")
                print(f"Response: {result}")
        
        elif args.add_users:
            csv_file = args.add_users
            default_password = "ke3pauT0m4t1onWe1rd"
            
            # Check if file exists
            if not os.path.exists(csv_file):
                print(f"Error: CSV file '{csv_file}' not found", file=sys.stderr)
                sys.exit(1)
            
            # Read CSV file
            users_created = []
            users_failed = []
            
            try:
                with open(csv_file, 'r') as f:
                    reader = csv.DictReader(f)
                    
                    # Validate CSV headers
                    if 'name' not in reader.fieldnames or 'email' not in reader.fieldnames:
                        print("Error: CSV file must have 'name' and 'email' columns", file=sys.stderr)
                        sys.exit(1)
                    
                    print(f"\nCreating users from {csv_file}...\n")
                    
                    for row in reader:
                        name = row.get('name', '').strip()
                        email = row.get('email', '').strip()
                        
                        if not name or not email:
                            print(f"Skipping row with missing name or email")
                            continue
                        
                        # Use email prefix (before @) as username
                        username = email.split('@')[0] if '@' in email else email
                        
                        print(f"Creating user {username} ({email})...", end=' ')
                        
                        # Create user
                        result = client.create_user(username, default_password, role='default')
                        
                        if result and 'user' in result and result.get('error') is None:
                            user_id = result['user'].get('id', 'N/A')
                            user_role = result['user'].get('role', 'N/A')
                            users_created.append({
                                'name': name,
                                'username': username,
                                'email': email,
                                'id': user_id,
                                'role': user_role
                            })
                            print(f"✓ ID: {user_id}")
                        else:
                            error_msg = result.get('error', 'Unknown error') if result else 'Failed to create user'
                            users_failed.append({
                                'name': name,
                                'username': username,
                                'email': email,
                                'error': error_msg
                            })
                            print(f"✗ Failed: {error_msg}")
                
                # Print summary
                print(f"\n{'='*60}")
                print(f"Summary:")
                print(f"{'='*60}")
                print(f"Successfully created: {len(users_created)}")
                print(f"Failed: {len(users_failed)}")
                
                if users_created:
                    print(f"\n{'Users Created:'}")
                    print(f"{'-'*60}")
                    print(f"{'Username':<20} {'Email':<30} {'Role':<10}")
                    print(f"{'-'*60}")
                    for user in users_created:
                        print(f"{user['username']:<20} {user['email']:<30} {user['role']:<10}")
                    
                    print(f"\nDefault password for all users: {default_password}")
                    print(f"Users can log in at: {client.base_url}")
                
                if users_failed:
                    print(f"\n{'Failed Users:'}")
                    print(f"{'-'*60}")
                    for user in users_failed:
                        print(f"{user['username']} ({user['email']}): {user['error']}")
                        
            except csv.Error as e:
                print(f"Error reading CSV file: {e}", file=sys.stderr)
                sys.exit(1)
            except Exception as e:
                print(f"Error processing users: {e}", file=sys.stderr)
                sys.exit(1)
    
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
