-- Users Table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    company_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ICP (Ideal Customer Profile) Table
CREATE TABLE icps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    target_type VARCHAR(10) NOT NULL CHECK (target_type IN ('B2B', 'B2C')),
    additional_criteria JSONB, -- flexible additional requirements

    -- B2B Specific Fields
    company_size_min INTEGER,
    company_size_max INTEGER,
    industries TEXT[], -- array of industry strings
    job_titles TEXT[], -- array of targeted job titles
    company_revenue_min BIGINT,
    company_revenue_max BIGINT,
    geographic_locations TEXT[], -- countries/regions

    -- B2C Specific Fields
    keywords TEXT[], -- search keywords
    exclude_keywords TEXT[], -- negative keywords

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
);

-- Campaigns Table
CREATE TABLE campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    icp_id UUID NOT NULL REFERENCES icps(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'running', 'paused', 'completed', 'failed')),

    -- campaign settings
    max_leads INTEGER DEFAULT 1000,
    target_lead_score_min DECIMAL(3,2) DEFAULT 0.5, -- minimum lead score (0.0 - 1.0)

    -- execution tracking
    leads_found INTEGER DEFAULT 0,
    leads_qualified INTEGER DEFAULT 0,
    scraping_started_at TIMESTAMP,
    scraping_completed_at TIMESTAMP,
    scorign_completed_at TIMESTAMP,
    report_generated_at TIMESTAMP,

    -- LangGraph workflow state
    workflow_state JSONB, -- stores state of LangGraph workflow execution
    workflow_result JSONB, -- final workflow results

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
);

-- Leads Table
CREATE TABLE leads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,

    -- Common lead data
    lead_type VARCHAR(10) NOT NULL CHECK (lead_type IN ('B2B', 'B2C')),
    source_url TEXT, -- URL where lead was found

    -- B2B Company Data
    company_name VARCHAR(255),
    company_website VARCHAR(255),
    company_industry VARCHAR(255),
    company_size INTEGER,
    company_revenue BIGINT,
    company_location VARCHAR(255), -- country/region
    company_description TEXT,
    
    -- B2B Contact Data (optional)
    contact_name VARCHAR(255),
    contact_title VARCHAR(255),
    contact_email VARCHAR(255),
    contact_linkedin VARCHAR(255),
    contact_phone VARCHAR(50),

    -- B2C Individual Data
    individual_name VARCHAR(255),
    individual_email VARCHAR(255),
    individual_location VARCHAR(50),
    individual_age INTEGER,
    individual_interests TEXT[], -- array of interests
    individual_demographics JSONB, -- flexible demographics data

    -- Lead Qualification
    lead_score DECIMAL(3,2) DEFAULT 0.0, -- score between
    lead_temperature VARCHAR(10) CHECK (lead_temperature IN ('cold', 'warm', 'hot')),
    qualification_notes TEXT, -- notes from qualification process
    disqualification_reason TEXT, -- reason if disqualified

    -- Raw scraped data
    raw_data JSONB, -- complete scraped data for reference

    ststus VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'qualified', 'disqualified', 'contacted', 'converted')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Campaign reports Table
CREATE TABLE campaign_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,

    -- Report Content
    summary TEXT,
    total_leads_found INTEGER,
    qualified_leads_count INTEGER,
    hot_leads_count INTEGER,
    warm_leads_count INTEGER,
    cold_leads_count INTEGER,

    -- Strategic Insights
    key_insights TEXT[],
    recommended_actions TEXT[],
    industry_breakdown JSONB,
    geographic_breakdown JSONB,

    -- Outreach Recommendations
    outreach_strategy TEXT,
    messaging_recommendations JSONB, -- personalized message templates

    -- Performance Metrics
    icp_match_rate DECIMAL(5,2), -- percentage of leads matching ICP
    data_quality_score DECIMAL(3,2), -- quality of scraped data (0.0 - 1.0)

    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Background Jobs Table (for Redis job tracking)
CREATE TABLE background_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id VARCHAR(255) NOT NULL UNIQUE, -- Redis job ID
    job_type VARCHAR(50) NOT NULL, -- type of job (e.g. 'scrape', 'score', 'report_generation')
    campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    status VARCHAR(20) DEFAULT 'queued' CHECK (status IN ('queued', 'running', 'completed', 'failed')),
    progress INTEGER DEFAULT 0, -- percentage progress
    error_message TEXT,
    result JSONB,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- API Keys Table
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    service_name VARCHAR(100) NOT NULL, -- e.g. 'scraperapi', 'openai', etc.
    encrypted_key TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_campaigns_user_id ON campaigns(user_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);
CREATE INDEX idx_leads_campaign_id ON leads(campaign_id);
CREATE INDEX idx_leads_lead_score ON leads(lead_score DESC);
CREATE INDEX idx_leads_temperature ON leads(lead_temperature);
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_icps_user_id ON icps(user_id);
CREATE INDEX idx_background_jobs_campaign_id ON background_jobs(campaign_id);
CREATE INDEX idx_background_jobs_status ON background_jobs(status);

-- Trigger to update updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_icps_updated_at BEFORE UPDATE ON icps FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_campaigns_updated_at BEFORE UPDATE ON campaigns FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_leads_updated_at BEFORE UPDATE ON leads FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();