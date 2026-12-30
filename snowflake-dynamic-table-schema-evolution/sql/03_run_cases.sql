-- 03_run_cases.sql: runs all 13 cases against all 6 styles. Takes about 15 minutes on an X-Small.
-- To run a single case instead: CALL RUN_CASE('C01');
USE ROLE ACCOUNTADMIN;
USE SCHEMA DT_EVOLUTION_POC.POC;
USE WAREHOUSE POC_DT_EVOLUTION_XS;

EXECUTE IMMEDIATE
$$
DECLARE
    V_CASE VARCHAR;
    CUR CURSOR FOR SELECT CASE_ID FROM CASES ORDER BY CASE_ID;
BEGIN
    FOR R IN CUR DO
        V_CASE := R.CASE_ID;
        CALL RUN_CASE(:V_CASE);
    END FOR;
    RETURN 'all cases done';
END;
$$;
