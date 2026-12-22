-- MediDrop database schema
-- Consolidated from the supplied MySQL 8.0.35 table exports.
-- Schema only: this file does not contain patient, user, or application records.
-- Review the security and design notes before using this schema beyond a local demo.

CREATE DATABASE IF NOT EXISTS `pharmacy_dispenser`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE `pharmacy_dispenser`;

-- Tables are ordered to satisfy foreign-key dependencies.

-- Table: users
CREATE TABLE `users` (
  `userID` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `passwordHash` varchar(255) NOT NULL,
  `role` enum('Admin','Staff','Doctor','Pharmacist') DEFAULT 'Staff',
  `createdAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `needsPasswordReset` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`userID`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: patients
CREATE TABLE `patients` (
  `patientID` int NOT NULL AUTO_INCREMENT,
  `patientCode` varchar(20) DEFAULT NULL,
  `name` varchar(100) NOT NULL,
  `ICnumber` varchar(20) NOT NULL,
  `birthdate` date NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `phoneNumber` varchar(20) DEFAULT NULL,
  `faceID` text,
  `passwordHash` varchar(255) DEFAULT NULL,
  `createdAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`patientID`),
  UNIQUE KEY `ICnumber` (`ICnumber`),
  UNIQUE KEY `patientCode` (`patientCode`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: medicines
CREATE TABLE `medicines` (
  `medicineID` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `genericName` varchar(100) DEFAULT NULL,
  `strength` varchar(50) DEFAULT NULL,
  `form` varchar(50) DEFAULT NULL,
  `packSize` varchar(50) DEFAULT NULL,
  `stockLevel` int DEFAULT '0',
  `purpose` varchar(255) DEFAULT NULL,
  `createdAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`medicineID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: doctors
CREATE TABLE `doctors` (
  `doctorID` int NOT NULL AUTO_INCREMENT,
  `doctorCode` varchar(20) DEFAULT NULL,
  `name` varchar(100) NOT NULL,
  `department` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `phoneNumber` varchar(20) DEFAULT NULL,
  `createdAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `userID` int DEFAULT NULL,
  PRIMARY KEY (`doctorID`),
  UNIQUE KEY `doctorCode` (`doctorCode`),
  UNIQUE KEY `userID` (`userID`),
  CONSTRAINT `fk_doctor_user` FOREIGN KEY (`userID`) REFERENCES `users` (`userID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: pharmacists
CREATE TABLE `pharmacists` (
  `pharmacistID` int NOT NULL AUTO_INCREMENT,
  `pharmacistCode` varchar(20) DEFAULT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `phoneNumber` varchar(20) DEFAULT NULL,
  `createdAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `userID` int DEFAULT NULL,
  PRIMARY KEY (`pharmacistID`),
  UNIQUE KEY `pharmacistCode` (`pharmacistCode`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `userID` (`userID`),
  CONSTRAINT `fk_pharmacist_user` FOREIGN KEY (`userID`) REFERENCES `users` (`userID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: prescriptions
CREATE TABLE `prescriptions` (
  `prescriptionID` int NOT NULL AUTO_INCREMENT,
  `prescCode` varchar(20) DEFAULT NULL,
  `patientID` int NOT NULL,
  `doctorID` int DEFAULT NULL,
  `QRcode` text,
  `status` enum('Pending','Verified','Active','Completed','Rejected') DEFAULT 'Pending',
  `verifiedBy` int DEFAULT NULL,
  `rejectionReason` varchar(255) DEFAULT NULL,
  `createdAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`prescriptionID`),
  UNIQUE KEY `prescCode` (`prescCode`),
  KEY `patientID` (`patientID`),
  KEY `doctorID` (`doctorID`),
  KEY `fk_verified_by` (`verifiedBy`),
  CONSTRAINT `fk_verified_by` FOREIGN KEY (`verifiedBy`) REFERENCES `pharmacists` (`pharmacistID`) ON DELETE SET NULL,
  CONSTRAINT `prescriptions_ibfk_1` FOREIGN KEY (`patientID`) REFERENCES `patients` (`patientID`) ON DELETE CASCADE,
  CONSTRAINT `prescriptions_ibfk_2` FOREIGN KEY (`doctorID`) REFERENCES `doctors` (`doctorID`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: prescription_items
CREATE TABLE `prescription_items` (
  `itemID` int NOT NULL AUTO_INCREMENT,
  `prescriptionID` int NOT NULL,
  `medicineID` int NOT NULL,
  `quantity` int NOT NULL,
  `supplyDays` int DEFAULT '30',
  `direction` varchar(500) DEFAULT NULL,
  `indication` varchar(500) DEFAULT NULL,
  `refills` int DEFAULT '0',
  `lastCollectedDate` date DEFAULT NULL,
  PRIMARY KEY (`itemID`),
  KEY `prescriptionID` (`prescriptionID`),
  KEY `medicineID` (`medicineID`),
  CONSTRAINT `prescription_items_ibfk_1` FOREIGN KEY (`prescriptionID`) REFERENCES `prescriptions` (`prescriptionID`) ON DELETE CASCADE,
  CONSTRAINT `prescription_items_ibfk_2` FOREIGN KEY (`medicineID`) REFERENCES `medicines` (`medicineID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: auth_logs
CREATE TABLE `auth_logs` (
  `logID` int NOT NULL AUTO_INCREMENT,
  `patientID` int DEFAULT NULL,
  `username` varchar(50) DEFAULT NULL,
  `userRole` varchar(20) DEFAULT NULL,
  `actionType` varchar(50) NOT NULL,
  `status` enum('Success','Failed') NOT NULL,
  `details` varchar(255) DEFAULT NULL,
  `timestamp` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`logID`),
  KEY `patientID` (`patientID`),
  CONSTRAINT `auth_logs_ibfk_1` FOREIGN KEY (`patientID`) REFERENCES `patients` (`patientID`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Table: dispense_history
CREATE TABLE `dispense_history` (
  `historyID` int NOT NULL AUTO_INCREMENT,
  `itemID` int NOT NULL,
  `collectionDate` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `refillsRemaining` int DEFAULT NULL,
  PRIMARY KEY (`historyID`),
  KEY `itemID` (`itemID`),
  CONSTRAINT `dispense_history_ibfk_1` FOREIGN KEY (`itemID`) REFERENCES `prescription_items` (`itemID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- End of schema.
-- No DROP TABLE statements are included; existing tables will not be deleted.