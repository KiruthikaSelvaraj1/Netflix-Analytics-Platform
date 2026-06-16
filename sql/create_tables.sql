-- Table: public.netflix_titles
DROP TABLE IF EXISTS public.netflix_titles;
CREATE TABLE public.netflix_titles (
    show_id varchar PRIMARY KEY,
    type varchar,
    title varchar,
    director varchar,
    cast text,
    country varchar,
    date_added date,
    release_year int,
    rating varchar,
    duration varchar,
    duration_value int,
    duration_unit varchar,
    description text,
    listed_in varchar,
    year_added int,
    is_movie boolean
);

-- Indexes for common analytical queries
CREATE INDEX idx_netflix_country ON public.netflix_titles (country);
CREATE INDEX idx_netflix_type ON public.netflix_titles (type);
CREATE INDEX idx_netflix_year_added ON public.netflix_titles (year_added);
CREATE INDEX idx_netflix_release_year ON public.netflix_titles (release_year);

-- Constraints and validation rules
ALTER TABLE public.netflix_titles
    ADD CONSTRAINT chk_duration_value_nonneg CHECK (duration_value IS NULL OR duration_value >= 0);

