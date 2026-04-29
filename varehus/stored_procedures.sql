-- ============================================================
-- Stored Procedures for varehusprosjektet
-- ============================================================
-- Kjør denne filen én gang i MySQL Workbench eller via CLI:
--   mysql -u root -p varehusdb < stored_procedures.sql
--
-- OBS: Legg også til FakturaNr-kolonnen hvis den mangler:
--   ALTER TABLE ordre ADD FakturaNr VARCHAR(30) UNIQUE;
-- ============================================================

USE varehusdb;

-- Rydd bort gammel versjon
DROP PROCEDURE IF EXISTS GetAllCustomers;

DELIMITER //

-- ----------------------------------------------------------
-- GetAllCustomers
-- Henter alle kunder sortert på etternavn og fornavn.
-- Brukes av customer_service.py via call_procedure().
-- ----------------------------------------------------------
CREATE PROCEDURE GetAllCustomers()
BEGIN
    SELECT KNr, Fornavn, Etternavn, Adresse, PostNr
    FROM kunde
    ORDER BY Etternavn, Fornavn;
END //

DELIMITER ;

-- Bekreft at prosedyren ble opprettet:
-- SHOW PROCEDURE STATUS WHERE Db = 'varehusdb';
