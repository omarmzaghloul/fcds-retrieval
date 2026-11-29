PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS COURSE_PREREQUISITES;
DROP TABLE IF EXISTS PROGRAM_CURRICULUM;
DROP TABLE IF EXISTS COURSES;
DROP TABLE IF EXISTS PROGRAMS;

CREATE TABLE PROGRAMS (
    program_code TEXT PRIMARY KEY,
    name_en TEXT NOT NULL,
    name_ar TEXT NOT NULL
);

CREATE TABLE COURSES (
    course_code TEXT PRIMARY KEY,
    course_name TEXT NOT NULL,
    credit_hours INTEGER NOT NULL,
    lecture_hours INTEGER NOT NULL,
    practical_hours INTEGER NOT NULL
);

CREATE TABLE PROGRAM_CURRICULUM (
    program_code TEXT NOT NULL,
    course_code TEXT NOT NULL,
    level INTEGER,       -- 1, 2, 3, or 4 (NULL if general elective)
    semester INTEGER,    -- 1 to 8, or 0 for Summer (NULL if elective)
    is_mandatory INTEGER NOT NULL CHECK (is_mandatory IN (0, 1)), -- 1 = Mandatory, 0 = Elective
    PRIMARY KEY (program_code, course_code),
    FOREIGN KEY (program_code) REFERENCES PROGRAMS(program_code) ON DELETE CASCADE,
    FOREIGN KEY (course_code) REFERENCES COURSES(course_code) ON DELETE CASCADE
);

CREATE TABLE COURSE_PREREQUISITES (
    course_code TEXT NOT NULL,
    prereq_code TEXT NOT NULL,
    PRIMARY KEY (course_code, prereq_code),
    FOREIGN KEY (course_code) REFERENCES COURSES(course_code) ON DELETE CASCADE,
    FOREIGN KEY (prereq_code) REFERENCES COURSES(course_code) ON DELETE CASCADE
);
