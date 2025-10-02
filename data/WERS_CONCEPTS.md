# WERS Concepts Dictionary

## Core Concepts

### WERS
**Workplace Engineering Release System** - The corporate system used for managing engineering changes, product releases, and documentation. It requires appropriate training and access rights to use.

### Concern
A **request or proposal to change a product**. It does not actually change the product or its entry in the WERS database; it is the carrier for a proposed change. It identifies a subject which may require engineering and/or release action and documents the initiation of a new product or the revision of an existing product design. The Concern notifies all affected Activities of future demands on resources.

**Reasons to open a Concern:**
- Initiate a new product
- Change existing product design or function
- Improve quality
- Communicate an issue with fit, finish, function, manufacturability, assembly, or operation of a product or part
- Amend cost status

### Notice
A formal release document that is created after a Concern is approved. The Notice enables the actual release of changes to production after Concern approval and includes associated CAD work completion.

### Action Codes
Codes that define the type of change action being performed on a part:
- **RP** (Replace Part): Replace a part with a new part number
- **RV** (Revise): Revision of a currently released record without changing Part Number or Function ID (e.g., Usage change, Drawing update, Qty change, Cost update only)
- **DP** (Delete Part): Delete (effect out) all Product Type Vehicle Lines (PTVLs) and usages of a Part Function record globally from WERS
- **AP** (Add Part): Add a new part to WERS
- **AC** (Activity Complete): Status indicating an Activity has completed its work on a Concern

### Effective Points
Timing points that define when a change becomes effective in production. These are tied to specific build events and vehicle programs. Examples include:
- **X0, X1**: Early program phases (AP0xxx, AP1xxx) - M1 build event
- **M1**: First milestone build event (AP2xxx)
- **VP**: Verification Prototype (AP3xxx)
- **TT, PP, Job1**: Tool Try, Pre-Production, Job 1 (S4Pxxx)
- **J4Pxxx**: PJ1 (90 days after Job1)
- **XS4Pxxx, D-Date**: Running changes post-Job1 (format: Dyymmdd, e.g., D141231)

### Effective In/Out Points
Specific dates or build points that define when a part design becomes active (Effective In) or is discontinued (Effective Out) in production. These must be specified for all parts and next assemblies.

## System Screens

### ECC - Engineering Concern Control (C) Screen
Provides information about which Activities and vehicle lines are affected by a Concern. Shows which programs are still under investigation or have been approved. WERS automatically adds vehicle lines and Activities based on Final Assembly part usage.

### Engineering Activities (E) Screen
Screen showing engineering activities associated with a Concern.

### Concern Worksheet (1) Screen
The main worksheet screen for working on a Concern. Contains the "RESP: __" field where AC status is added when Activity Complete criteria are met.

### Concern Parts (B) Screen
Screen where part-specific information is entered, including:
- Part Number and Function ID
- Engineering Direction
- Usage with Effective in/out points
- Part Service information
- Cost and weight data
- Next Assemblies with Effective points (for Components)

### Resolution (R) Screen
Screen used to document the resolution and details of how the Concern will be implemented, including supplier information and testing requirements.

### Approval Screens (A) Screen
Screen where required approvers are entered for Concern approval. Used to communicate/share Concern with others before it is AC'ed.

## Process & Authorization

### PMT
**Program Management Team** - The team responsible for managing vehicle programs. PMT Leaders help identify which Change Management Meetings (CMMs) need to be attended.

### Program Management Authorization Flag
A flag indicating whether Program Management has authorized the Concern (shown as "Pgm Mgt Auth" on the ECC screen).

### CMM - Change Management Meeting
Meeting where Concerns are presented and reviewed. Prerequisites for authorizing a Concern typically include:
- All Activities are closed
- All vehicle lines have approved
- Affected Cost PAT/CPE-DF approval is given

### WACTS
Screen that displays the steps (SEQ NBR) that must be signed off in sequential order to enable Notice release after Concern approval, including associated CAD work. Each step is assigned to an Individual or an Activity responsible for ensuring timely event completion.

### Concurred
Status indicating agreement or approval from relevant parties on a Concern or specific aspects of it.

### Authorization Flag
Flag indicating whether proper authorization has been granted for proceeding with a Concern or change.

## Build & Production

### Build Event
Specific milestones in the vehicle production timeline:
- **M1**: First milestone build
- **VP**: Verification Prototype
- **TT**: Tool Try
- **PP**: Pre-Production
- **Job1**: First production vehicle
- **PJ1**: Post Job1 phase (Job1 + 90 days)

### Plants Affected
Field showing all assembly plants that will be affected by the proposed change.

### Product Affinities
Relationships between products, components, and vehicle lines that share common parts or designs.

## Parts & Components

### CPSC
**Component Part Specification Code** - A classification code that categorizes the part along with Activity and Sequence to create a complete Function ID.

### C/F Indicator
Designates whether a part is a:
- **C**: Component function
- **F**: Final Assembly

### Bailed Parts
Parts that require approval from the Bailment Governance Board prior to being loaded to a Concern. Includes module types:
- **B**: Bailed part (requires special handling)
- **M**: Non-bailed part sent to outside assembler, shipped in as part of module/complete assembly
- **L**: Lead Part - Module/assembly part representing assembly made up of 'B' or 'M' type parts

### Non-Bailed Parts
Parts that are:
- **N**: Non-Applicable - Not bailed and not part of a module, sent directly to Ford assembly plant
- **P**: Port Modification Center Part - Installed at a Port Modification Center
- **Blank**: Components not bailed or part of a module (optional on components only)

### Master Part Number Registry (MPNR)
Central registry system for managing part numbers.

### Rework Part
A part that requires rework or modification.

### Service Interchangeability
Indicates whether parts can be used interchangeably for service/replacement purposes.

## Quality & Compliance

### Causal Factor / Causal Factor Code
Codes that identify the reason or attribute driving the change. Examples include:
- **A***: Craftsmanship
- **G***: Air leakage
- **J***: Durability/Reliability/Corrosion
- **F***: Fuel Economy (incl. Weight, Aero)
- **H***: Heat Management
- **N***: NVH (less Squeak & Rattle)
- **P***: Performance Feel
- **R***: Safety/Regulatory
- **Y***: Security
- **I***: Serviceability
- **L***: Shift Quality
- **T***: Squeak & Rattle
- **V***: Vehicle Dynamics
- **E***: Vehicle Ergonomics
- **W***: Water & Dirt Management
- **Z***: Other Attribute
- **BA**: BOM - Usage, Feature Code, Quantity
- **BB**: BOM Correction (clerical Error)
- **C***: Cost Reduction
- **MC**: Assembly Plant Commonization

### PPAP
**Production Part Approval Process** - Quality validation process required from suppliers before parts can be used in production. PO dates must support PPAP timing requirements.

### Homologation / Homologation Affinity
Regulatory certification and compliance requirements. Indicates if homologation (vehicle type approval for legal sale) is affected by the requested change.

### Safety Compliance
Requirements and validation ensuring changes meet safety standards and regulations.

## Technical & Engineering

### CAD
**Computer-Aided Design** - Design work and drawings required for part changes. CAD activities must be completed before Notice release.

### Engineering Direction
Clear instructions using official codes (not free-form text) that specify what engineering changes are required. Must match with the action indicator (action code).

### Design Change
A modification to the design specifications of a part or assembly.

### Quantity Change
A change in the quantity of parts used, without changing the part itself.

### Design Lead
The engineer or team responsible for leading the design aspects of a change.

### Design Authority Codes
Codes indicating who has authority over the design of specific parts or systems.

## Status & Workflow

### Concern Status
Current state of a Concern in the workflow (e.g., A, AC, C - Authorized, Activity Complete, etc.).

### Notice Status
Current state of a Notice in the release process.

### Rejection Process
Process for handling Concerns or Notices that are rejected and require rework or cancellation.

### Response Code
Codes used to indicate responses or actions taken on Concerns or Notices.

## Cost & Specifications

### Delta Cost Entry
Entry showing the change in cost (increase or decrease) resulting from the proposed change.

### Delta Weight Entry
Entry showing the change in weight resulting from the proposed change.

### MMA
**Module Manufacturing Authorization** - Authorization related to module manufacturing and bailed parts.

## Additional Elements

### GEMSS decks
Documentation or data sets related to GEMSS (Global Engineering Materials Specification System).

### Supplier Code
Code identifying the supplier responsible for manufacturing the part.

### Primary and Minor Feature Codes
Codes that define primary and secondary features or characteristics of parts.

### WERS Signon Validation Screen
The initial screen when accessing WERS, where users select their function (Tables, Concerns, Alerts, etc.).

### Effective Dates (XVL changes)
Specific dates when changes take effect for cross-vehicle line changes.

### PPM
**Parts Per Million** - Quality metric measuring defect rates.

### SAR
**Service Action Report** - Documentation of service-related actions or issues.

### CPE
**Chief Program Engineer** - Senior engineer responsible for overall program management and technical decisions.

### ECC
**Engineering Concern Control** - See "Engineering Concern Control (C) Screen" above.