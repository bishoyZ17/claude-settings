---
name: database-design
description: Expert guide for database schema design, Supabase/PostgreSQL best practices, RLS policies, and optimizations. Use when designing tables, relationships, or implementing data models.
---

# Database Design Skill

## Overview

This skill helps you design efficient, scalable database schemas for your Next.js + Supabase application. From table design to RLS policies, this covers everything you need for robust data modeling.

## Database Design Principles

### 1. Normalization
Organize data to reduce redundancy and improve integrity.

**❌ Bad - Denormalized:**
```sql
CREATE TABLE orders (
  id UUID PRIMARY KEY,
  customer_name TEXT,
  customer_email TEXT,
  customer_address TEXT,
  product_name TEXT,
  product_price DECIMAL
);
```

**✅ Good - Normalized:**
```sql
CREATE TABLE customers (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL,
  address TEXT
);

CREATE TABLE products (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  price DECIMAL NOT NULL
);

CREATE TABLE orders (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  customer_id UUID REFERENCES customers(id) ON DELETE CASCADE,
  product_id UUID REFERENCES products(id) ON DELETE RESTRICT,
  quantity INTEGER NOT NULL DEFAULT 1,
  created_at TIMESTAMP DEFAULT NOW()
);
```

### 2. Use Appropriate Data Types
```sql
-- ✅ Correct types
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email TEXT NOT NULL,                    -- Use TEXT, not VARCHAR in Postgres
  age INTEGER CHECK (age >= 0),
  balance DECIMAL(10, 2),                 -- For money
  is_active BOOLEAN DEFAULT true,
  metadata JSONB,                         -- Use JSONB for JSON data
  created_at TIMESTAMPTZ DEFAULT NOW()    -- Use TIMESTAMPTZ, not TIMESTAMP
);
```

## Common Schema Patterns

### One-to-Many Relationship
```sql
-- Users can have many posts
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  content TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for fast lookups
CREATE INDEX idx_posts_user_id ON posts(user_id);
```

### Many-to-Many Relationship
```sql
-- Students can enroll in many courses, courses can have many students
CREATE TABLE students (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL
);

CREATE TABLE courses (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  code TEXT UNIQUE NOT NULL
);

-- Junction table
CREATE TABLE enrollments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  course_id UUID NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  enrolled_at TIMESTAMPTZ DEFAULT NOW(),
  grade TEXT,
  UNIQUE(student_id, course_id)  -- Prevent duplicate enrollments
);

CREATE INDEX idx_enrollments_student ON enrollments(student_id);
CREATE INDEX idx_enrollments_course ON enrollments(course_id);
```

### Self-Referencing (Tree Structure)
```sql
-- Comments can reply to other comments
CREATE TABLE comments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  parent_id UUID REFERENCES comments(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_comments_parent ON comments(parent_id);
```

### Polymorphic Relationships
```sql
-- Likes can apply to posts or comments
CREATE TABLE likes (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  likeable_type TEXT NOT NULL CHECK (likeable_type IN ('post', 'comment')),
  likeable_id UUID NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, likeable_type, likeable_id)
);

CREATE INDEX idx_likes_likeable ON likes(likeable_type, likeable_id);
```

## Row Level Security (RLS)

### Enable RLS
```sql
ALTER TABLE posts ENABLE ROW LEVEL SECURITY;
```

### Common RLS Policies

**1. Users can only read their own data:**
```sql
CREATE POLICY "Users can read own posts"
ON posts FOR SELECT
USING (auth.uid() = user_id);
```

**2. Users can insert their own data:**
```sql
CREATE POLICY "Users can create posts"
ON posts FOR INSERT
WITH CHECK (auth.uid() = user_id);
```

**3. Users can update their own data:**
```sql
CREATE POLICY "Users can update own posts"
ON posts FOR UPDATE
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);
```

**4. Users can delete their own data:**
```sql
CREATE POLICY "Users can delete own posts"
ON posts FOR DELETE
USING (auth.uid() = user_id);
```

**5. Public read, authenticated write:**
```sql
-- Anyone can read
CREATE POLICY "Public can read posts"
ON posts FOR SELECT
USING (true);

-- Only authenticated users can create
CREATE POLICY "Authenticated users can create posts"
ON posts FOR INSERT
WITH CHECK (auth.role() = 'authenticated');
```

**6. Role-based access:**
```sql
-- Admins can do anything
CREATE POLICY "Admins have full access"
ON posts FOR ALL
USING (
  EXISTS (
    SELECT 1 FROM users
    WHERE id = auth.uid() AND role = 'admin'
  )
);
```

**7. Time-based access:**
```sql
-- Users can only edit posts within 1 hour of creation
CREATE POLICY "Users can edit recent posts"
ON posts FOR UPDATE
USING (
  auth.uid() = user_id
  AND created_at > NOW() - INTERVAL '1 hour'
);
```

### Bypass RLS (Service Role)
```typescript
// Use service role key for admin operations
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.SUPABASE_SERVICE_ROLE_KEY!  // Bypasses RLS
)

// This ignores RLS policies
const { data } = await supabase.from('posts').select('*')
```

## Indexes for Performance

### Single Column Index
```sql
-- Speed up queries by email
CREATE INDEX idx_users_email ON users(email);
```

### Composite Index
```sql
-- Speed up queries by user_id and created_at together
CREATE INDEX idx_posts_user_created ON posts(user_id, created_at DESC);
```

### Partial Index
```sql
-- Only index active users
CREATE INDEX idx_active_users ON users(email) WHERE is_active = true;
```

### Full-Text Search Index
```sql
-- Enable full-text search on posts
CREATE INDEX idx_posts_search ON posts USING gin(to_tsvector('english', title || ' ' || content));

-- Query with full-text search
SELECT * FROM posts
WHERE to_tsvector('english', title || ' ' || content) @@ plainto_tsquery('search term');
```

## Advanced Patterns

### Soft Deletes
```sql
CREATE TABLE posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  deleted_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for filtering out deleted records
CREATE INDEX idx_posts_not_deleted ON posts(id) WHERE deleted_at IS NULL;

-- RLS policy excluding deleted records
CREATE POLICY "Users see non-deleted posts"
ON posts FOR SELECT
USING (deleted_at IS NULL);
```

### Audit Trail
```sql
CREATE TABLE audit_log (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  table_name TEXT NOT NULL,
  record_id UUID NOT NULL,
  action TEXT NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
  old_data JSONB,
  new_data JSONB,
  user_id UUID REFERENCES users(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Trigger function
CREATE OR REPLACE FUNCTION audit_trigger()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO audit_log (table_name, record_id, action, old_data, new_data, user_id)
  VALUES (
    TG_TABLE_NAME,
    COALESCE(NEW.id, OLD.id),
    TG_OP,
    CASE WHEN TG_OP = 'DELETE' THEN to_jsonb(OLD) ELSE NULL END,
    CASE WHEN TG_OP IN ('INSERT', 'UPDATE') THEN to_jsonb(NEW) ELSE NULL END,
    auth.uid()
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Apply to table
CREATE TRIGGER posts_audit
AFTER INSERT OR UPDATE OR DELETE ON posts
FOR EACH ROW EXECUTE FUNCTION audit_trigger();
```

### Timestamps
```sql
CREATE TABLE posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER posts_updated_at
BEFORE UPDATE ON posts
FOR EACH ROW EXECUTE FUNCTION update_updated_at();
```

### Counters (Denormalization for Performance)
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  posts_count INTEGER DEFAULT 0
);

-- Increment counter on insert
CREATE OR REPLACE FUNCTION increment_posts_count()
RETURNS TRIGGER AS $$
BEGIN
  UPDATE users SET posts_count = posts_count + 1 WHERE id = NEW.user_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER posts_count_increment
AFTER INSERT ON posts
FOR EACH ROW EXECUTE FUNCTION increment_posts_count();

-- Decrement counter on delete
CREATE OR REPLACE FUNCTION decrement_posts_count()
RETURNS TRIGGER AS $$
BEGIN
  UPDATE users SET posts_count = posts_count - 1 WHERE id = OLD.user_id;
  RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER posts_count_decrement
AFTER DELETE ON posts
FOR EACH ROW EXECUTE FUNCTION decrement_posts_count();
```

## Constraints

### Primary Key
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4()
);
```

### Foreign Key
```sql
CREATE TABLE posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE
);
```

### Unique Constraint
```sql
CREATE TABLE users (
  email TEXT UNIQUE NOT NULL
);

-- Composite unique
CREATE TABLE user_settings (
  user_id UUID,
  setting_key TEXT,
  UNIQUE(user_id, setting_key)
);
```

### Check Constraint
```sql
CREATE TABLE products (
  price DECIMAL CHECK (price > 0),
  stock INTEGER CHECK (stock >= 0),
  status TEXT CHECK (status IN ('active', 'inactive', 'discontinued'))
);
```

### Not Null
```sql
CREATE TABLE users (
  email TEXT NOT NULL,
  name TEXT NOT NULL
);
```

## Migrations with Supabase

### Create Migration
```bash
npx supabase migration new create_posts_table
```

### Migration File
```sql
-- supabase/migrations/20240101000000_create_posts_table.sql

-- Create table
CREATE TABLE posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  content TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create index
CREATE INDEX idx_posts_user_id ON posts(user_id);

-- Enable RLS
ALTER TABLE posts ENABLE ROW LEVEL SECURITY;

-- Create policies
CREATE POLICY "Users can read own posts"
ON posts FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "Users can create posts"
ON posts FOR INSERT
WITH CHECK (auth.uid() = user_id);
```

### Apply Migration
```bash
npx supabase db push
```

## Querying with Supabase

### Basic Queries
```typescript
// Select all
const { data } = await supabase.from('posts').select('*')

// Select specific columns
const { data } = await supabase.from('posts').select('id, title')

// Filter
const { data } = await supabase
  .from('posts')
  .select('*')
  .eq('user_id', userId)

// Join tables
const { data } = await supabase
  .from('posts')
  .select(`
    *,
    users (
      id,
      name,
      email
    )
  `)
```

### Advanced Queries
```typescript
// Count
const { count } = await supabase
  .from('posts')
  .select('*', { count: 'exact', head: true })

// Pagination
const { data } = await supabase
  .from('posts')
  .select('*')
  .range(0, 9)  // First 10 items

// Order
const { data } = await supabase
  .from('posts')
  .select('*')
  .order('created_at', { ascending: false })

// Full-text search
const { data } = await supabase
  .from('posts')
  .select('*')
  .textSearch('title', 'search term')
```

## Best Practices Checklist

- [ ] Use UUIDs for primary keys
- [ ] Add created_at/updated_at timestamps
- [ ] Enable RLS on all tables
- [ ] Create indexes for foreign keys
- [ ] Use appropriate data types
- [ ] Add constraints (NOT NULL, CHECK)
- [ ] Use migrations for schema changes
- [ ] Implement soft deletes when needed
- [ ] Add audit trails for sensitive data
- [ ] Use TIMESTAMPTZ instead of TIMESTAMP
- [ ] Test RLS policies thoroughly
- [ ] Document complex relationships
- [ ] Use transactions for related operations

## When to Use This Skill

Invoke this skill when:
- Designing new database tables
- Setting up relationships
- Creating RLS policies
- Optimizing query performance
- Implementing soft deletes
- Setting up audit trails
- Writing migrations
- Debugging database issues
- Choosing data types
- Creating indexes
