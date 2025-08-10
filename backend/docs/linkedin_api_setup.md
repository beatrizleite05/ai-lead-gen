# LinkedIn API Integration Setup

## Overview

This directory contains a complete LinkedIn API integration using the Model Context Protocol (MCP) for standardized access within the CrewAI-based lead generation system.

## Features

- **Official LinkedIn API Integration**: Uses LinkedIn's official REST API v2
- **OAuth2 Authentication**: Secure authentication flow with token management
- **MCP-Compliant Tools**: Standardized tool interface for AI agents
- **Company & People Search**: Comprehensive search capabilities
- **Profile Enrichment**: Detailed profile data extraction
- **Email Pattern Generation**: Smart email address generation for contacts

## Setup Instructions

### 1. LinkedIn Developer Application

1. Go to [LinkedIn Developer Portal](https://developer.linkedin.com/)
2. Create a new application:
   - Application Name: "AI Lead Generation Tool"
   - LinkedIn Page: Your company LinkedIn page
   - Privacy Policy URL: Your privacy policy
   - Application Use: Select appropriate use case
3. In the "Auth" tab, add redirect URL: `http://localhost:8000/auth/linkedin/callback`
4. Note down your Client ID and Client Secret

### 2. Required LinkedIn API Products

Request access to these LinkedIn API products in your developer application:

- **Profile API**: Basic profile information
- **People Search API**: Search for people (may require approval)
- **Company Search API**: Search for companies
- **Marketing Developer Platform**: Advanced features (optional)

### 3. Environment Variables

Add these environment variables to your `.env` file:

```bash
# LinkedIn API Credentials
LINKEDIN_CLIENT_ID=your_client_id_here
LINKEDIN_CLIENT_SECRET=your_client_secret_here
LINKEDIN_REDIRECT_URI=http://localhost:8000/auth/linkedin/callback
LINKEDIN_ACCESS_TOKEN=  # Will be set after authentication

# MCP Server Configuration (optional)
LINKEDIN_MCP_HOST=localhost
LINKEDIN_MCP_PORT=3001
```

### 4. Install Dependencies

```bash
# Install MCP Python SDK
pip install "mcp[cli]"

# Or with uv
uv add "mcp[cli]"

# Install additional dependencies
pip install requests pydantic
```

### 5. Authentication Flow

#### Option A: Interactive Authentication
```python
from app.agents.tools import LinkedInOAuthTool

oauth_tool = LinkedInOAuthTool()

# Step 1: Get authorization URL
auth_result = oauth_tool._run("get_auth_url")
print(f"Visit: {auth_result['auth_url']}")

# Step 2: After user authorizes, exchange code for token
# (You'll get the code from the redirect URL)
token_result = oauth_tool._run("exchange_code", code="authorization_code_here")
print(f"Access Token: {token_result['access_token']}")
```

#### Option B: MCP Server Authentication
```bash
# Start the LinkedIn MCP server
python app/agents/linkedin_mcp_server.py

# In another terminal, test authentication
uv run mcp dev app/agents/linkedin_mcp_server.py
```

## Usage Examples

### 1. Basic LinkedIn Search

```python
from app.agents.tools import LinkedInSearchTool

linkedin_tool = LinkedInSearchTool()

# Search for contacts at a company
result = linkedin_tool._run(
    company_name="Microsoft",
    job_titles=["Software Engineer", "Product Manager", "Data Scientist"],
    location="Seattle",
    max_results=20
)

print(f"Found {result['total_found']} contacts")
for contact in result['contacts']:
    print(f"- {contact['name']}: {contact['job_title']} at {contact['company']}")
```

### 2. Using MCP Server Tools

```python
import asyncio
from app.agents.linkedin_mcp_server import LinkedInMCPServer

async def search_example():
    server = LinkedInMCPServer()
    
    # Authenticate first
    auth_result = await server.app.tools['linkedin_authenticate']("get_auth_url")
    print(f"Auth URL: {auth_result['auth_url']}")
    
    # After authentication, search for people
    search_result = await server.app.tools['linkedin_search_people'](
        company_name="OpenAI",
        job_titles=["AI Researcher", "Machine Learning Engineer"],
        max_results=15
    )
    
    return search_result

# Run the example
result = asyncio.run(search_example())
```

### 3. Integration with CrewAI Agents

```python
from crewai import Agent, Task, Crew
from app.agents.tools import LinkedInSearchTool, EmailVerificationTool

# Create specialized agent with LinkedIn tools
linkedin_agent = Agent(
    role='B2B Contact Enricher',
    goal='Find and enrich contact information for B2B leads',
    backstory="""You are an expert at finding decision-makers within target companies using LinkedIn search capabilities.""",
    tools=[LinkedInSearchTool(), EmailVerificationTool()],
    verbose=True
)

# Define task
contact_enrichment_task = Task(
    description="""
    Find key contacts at {company_name} with job titles: {job_titles}.
    For each contact found:
    1. Extract their LinkedIn profile information
    2. Generate potential email addresses
    3. Verify email deliverability where possible
    4. Format results for lead qualification
    """,
    agent=linkedin_agent,
    expected_output="Structured list of enriched contacts with contact details and qualification data"
)

# Create and run crew
crew = Crew(
    agents=[linkedin_agent],
    tasks=[contact_enrichment_task],
    verbose=True
)

result = crew.kickoff({
    "company_name": "Stripe",
    "job_titles": ["VP of Engineering", "Head of Product", "CTO"]
})
```

## Tool Descriptions

### LinkedInSearchTool
- **Purpose**: Search LinkedIn profiles and companies
- **Capabilities**: Company search, people search, profile enrichment
- **Authentication**: OAuth2 with stored tokens
- **Rate Limits**: Respects LinkedIn API limits

### LinkedInOAuthTool
- **Purpose**: Handle LinkedIn OAuth2 authentication
- **Capabilities**: Generate auth URLs, exchange codes, refresh tokens
- **Security**: Secure token storage and management

### EmailVerificationTool
- **Purpose**: Generate and verify email addresses
- **Capabilities**: Pattern generation, domain verification, deliverability scoring
- **Integration**: Works with LinkedIn profile data

### IndustryClassificationTool
- **Purpose**: Standardize industry descriptions
- **Capabilities**: Map free-form industry text to standard categories
- **Use Case**: Data normalization for ICP matching

## API Limits and Best Practices

### LinkedIn API Limits
- **Search API**: 500 requests per day (may vary by application)
- **Profile API**: Rate limited per user token
- **Best Practice**: Cache results and implement retry logic

### Compliance Notes
- **Data Usage**: Only use data as permitted by LinkedIn's terms
- **Privacy**: Respect user privacy and data protection regulations
- **Rate Limiting**: Implement proper rate limiting and backoff strategies
- **Terms of Service**: Ensure compliance with LinkedIn Developer Agreement

## Troubleshooting

### Common Issues

1. **Authentication Errors**
   - Check client ID and secret
   - Verify redirect URI matches exactly
   - Ensure application has necessary permissions

2. **API Access Denied**
   - Some APIs require LinkedIn approval
   - Check your application's product access
   - Verify user has appropriate LinkedIn permissions

3. **Rate Limiting**
   - Implement exponential backoff
   - Cache results when possible
   - Monitor API usage in LinkedIn Developer Portal

4. **Missing Profile Data**
   - Not all profile fields are publicly accessible
   - Some data requires user connections
   - Implement graceful fallbacks for missing data

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run tools with verbose output
linkedin_tool = LinkedInSearchTool()
result = linkedin_tool._run(..., debug=True)
```

## Production Considerations

1. **Token Storage**: Store access tokens securely (encrypted database)
2. **Error Handling**: Implement comprehensive error handling and logging
3. **Monitoring**: Monitor API usage and performance
4. **Scaling**: Consider caching and batch processing for large volumes
5. **Compliance**: Ensure compliance with data protection regulations

## Support

For issues related to:
- **LinkedIn API**: Check [LinkedIn Developer Documentation](https://docs.microsoft.com/en-us/linkedin/)
- **MCP Integration**: See [Model Context Protocol Documentation](https://modelcontextprotocol.io/)
- **CrewAI Integration**: Refer to [CrewAI Documentation](https://docs.crewai.com/)
