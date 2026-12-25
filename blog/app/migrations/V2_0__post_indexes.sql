CREATE INDEX ix_posts_status_id ON posts (status, id);
CREATE INDEX ix_posts_author_id ON posts (author_id);
CREATE INDEX ix_sessions_expiry ON login_sessions (expires_at);
