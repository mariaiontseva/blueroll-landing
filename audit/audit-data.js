/* Blueroll free self-audits: the question banks.
   Organised by the FSA's Safer Food, Better Business (SFBB) for caterers. In Scotland the same questions point to
   Food Standards Scotland's CookSafe manual; a question carries an "sc" block where the Scottish wording differs.

   Every fact here comes from a source listed in SOURCES and named in the question's "src" (section and safe method
   or House Rules heading). Read the whole safe method before changing a sentence. Do not add numbers that are not
   in a source. "basis" says whether the source calls it law ("law"), official guidance ("guidance") or good
   practice ("good").

   Tokens, replaced per nation by audit.js: {pack} {packShort} {diary} {review} {rating} {regulator}.
   Severity: 1 = fix first (direct food safety risk), 2 = important, 3 = good practice to tighten.
   Element: the FHRS element the question affects most: handling, structure or management. */
(function (root) {
  'use strict';

  var SOURCES = {
    sfbb: { label: 'FSA, Safer food, better business for caterers (full pack)', url: 'https://www.gov.uk/government/publications/safer-food-better-business-for-caterers' },
    fsaAllergen: { label: 'FSA, Allergen guidance for food businesses', url: 'https://www.gov.uk/government/publications/allergen-guidance-for-food-businesses/allergen-guidance-for-food-businesses' },
    fsaPpds: { label: "FSA, Introduction to allergen labelling for PPDS food (Natasha's Law)", url: 'https://www.gov.uk/government/publications/introduction-to-allergen-labelling-for-ppds-food' },
    fsaFhrs: { label: 'FSA, Food Hygiene Rating Scheme', url: 'https://www.gov.uk/government/publications/food-hygiene-rating-scheme/food-hygiene-rating-scheme' },
    cooksafe: { label: 'Food Standards Scotland, CookSafe manual', url: 'https://www.foodstandards.gov.scot/business-guidance/running-a-food-business/publications/cooksafe-guide' },
    fssAllergen: { label: 'Food Standards Scotland, Safely managing allergens in your food business', url: 'https://www.foodstandards.gov.scot/business-guidance/running-a-food-business/managing-allergens' },
    fssFhis: { label: 'Food Standards Scotland, Food Hygiene Information Scheme', url: 'https://www.foodstandards.gov.scot/consumers/food-safety/buying-food-eating-out/food-hygiene-information-scheme' },
    fssRegister: { label: 'Food Standards Scotland, Registering a food business', url: 'https://www.foodstandards.gov.scot/business-guidance/starting-a-new-business/registering-a-food-business' }
  };

  var NATIONS = {
    ew: {
      id: 'ew', label: 'England, Wales, Northern Ireland',
      tokens: { pack: 'your SFBB pack (or your own HACCP-based plan)', packShort: 'SFBB pack', diary: 'SFBB diary', review: '4-weekly review', rating: 'food hygiene rating', regulator: 'FSA' },
      scheme: 'Food Hygiene Rating Scheme (0 to 5)',
      system: "the FSA's Safer Food, Better Business (SFBB) for caterers",
      ratingSource: 'fsaFhrs'
    },
    sc: {
      id: 'sc', label: 'Scotland',
      tokens: { pack: 'your CookSafe House Rules (or your own HACCP-based plan)', packShort: 'CookSafe manual', diary: 'CookSafe Weekly Record', review: 'CookSafe review', rating: 'FHIS result', regulator: 'FSS' },
      scheme: 'Food Hygiene Information Scheme (Pass or Improvement Required)',
      system: "Food Standards Scotland's CookSafe manual",
      ratingSource: 'fssFhis'
    }
  };

  var ELEMENTS = {
    handling: { label: 'Hygienic food handling', detail: 'how food is prepared, cooked, reheated, cooled and stored' },
    structure: { label: 'Cleanliness and condition of the premises', detail: 'cleanliness, layout, lighting, ventilation, pest control and other facilities' },
    management: { label: 'Confidence in management', detail: 'the processes, training and systems that keep standards up' }
  };

  var SEVERITY = {
    1: 'Fix first: direct food safety risk',
    2: 'Important',
    3: 'Good practice to tighten'
  };

  var SECTIONS = [
    {
      id: 'cross-contamination', file: 'cross-contamination.html', title: 'Cross-contamination',
      h1: 'Cross-contamination self-audit',
      sfbb: 'SFBB: Cross-contamination', cooksafe: 'CookSafe: Cross Contamination Prevention and Personal Hygiene',
      summary: 'Raw and ready-to-eat food, boards and knives, handwashing, personal hygiene, cloths, allergen cross-contact and physical or chemical contamination.',
      intro: 'Cross-contamination is one of the most common causes of food poisoning. These questions follow the Cross-contamination safe methods in SFBB, so you can see where bacteria, allergens or objects could reach food in your kitchen.',
      element: 'handling',
      questions: [
        {
          id: 'cc-storage', topic: 'Raw and ready-to-eat storage', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Are raw meat, poultry, fish and eggs stored apart from ready-to-eat food: in a separate fridge, or below ready-to-eat food and covered if they share one?',
          why: 'Raw food is a main source of harmful bacteria. Ready-to-eat food will not be cooked again, so anything that drips onto it reaches the customer.',
          fix: 'Put raw meat, poultry, fish and eggs on the bottom shelves in covered containers, below ready-to-eat food. Keep unwashed fruit and vegetables away from ready-to-eat food and above raw meat. If you can, give raw food its own fridge.',
          src: { ew: [['sfbb', 'Cross-contamination: Separating foods (Storage)']], sc: [['cooksafe', 'House Rules: Cross Contamination Prevention (Storage)']] }
        },
        {
          id: 'cc-prep', topic: 'Raw and ready-to-eat preparation', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do you prepare raw and ready-to-eat food in separate areas, or at different times with a full clean and disinfect in between?',
          why: 'Bacteria from raw meat and poultry spread from boards, knives, cloths and surfaces to other food.',
          fix: 'Set aside an area for raw food. Where that is not possible, prepare ready-to-eat food first, then raw food, and do a two-stage clean (clean, then disinfect for the contact time) before ready-to-eat food goes back on that surface. Do not wash raw meat or poultry: it splashes bacteria around the sink.',
          src: { ew: [['sfbb', 'Cross-contamination: Separating foods (Preparation)']], sc: [['cooksafe', 'House Rules: Cross Contamination Prevention (Preparation, Temporary Raw Food Area)']] }
        },
        {
          id: 'cc-boards', topic: 'Boards, knives and colour coding', severity: 1, element: 'handling', basis: 'guidance',
          q: 'Do you use separate, colour-coded chopping boards, knives and utensils for raw and ready-to-eat food?',
          why: 'A board or knife used for raw meat carries bacteria to whatever it touches next. Colour coding makes the right choice obvious in a busy service.',
          fix: 'Buy colour-coded boards and knives, put up a chart showing which colour is for what, and replace boards that are scratched, pitted or scored.',
          src: { ew: [['sfbb', 'Cross-contamination: Separating foods; Maintenance']], sc: [['cooksafe', 'House Rules: Cross Contamination Prevention (Equipment)']] }
        },
        {
          id: 'cc-machines', topic: 'Slicers, mincers and vacuum packers', severity: 1, element: 'handling', basis: 'guidance',
          q: 'If you use slicers, mincers or vacuum packers, is each one kept for either raw or ready-to-eat food, never both? (Answer Yes if you do not use these machines.)',
          why: 'These machines have many moving parts and are very hard to clean fully, so bacteria from raw food can reach ready-to-eat food.',
          fix: 'Give each machine one job and label it "raw only" or "ready-to-eat only". If you have one machine and need both, buy a second one. If you are unsure, ask the environmental health team at your local council.',
          src: { ew: [['sfbb', 'Cross-contamination: Separating foods (Think twice: equipment with moving parts)']], sc: [['cooksafe', 'House Rules: Cross Contamination Prevention (dual use of equipment)']] }
        },
        {
          id: 'cc-basin', topic: 'Handwashing facilities', severity: 1, element: 'structure', basis: 'guidance', mock: true,
          q: 'Is there a wash hand basin with warm running water, liquid soap and disposable towels where food is prepared, kept clear and stocked?',
          why: 'Handwashing is one of the best ways to stop bacteria and viruses spreading, and it only happens when the basin is easy to reach and stocked.',
          fix: 'Keep the basin clear and use it only for handwashing. Check soap, towels and hot water as part of your opening checks.',
          src: { ew: [['sfbb', 'Cleaning: Handwashing (Check it); Management: Opening and closing checks']], sc: [['cooksafe', 'House Rules: Personal Hygiene (Hand Washing)']] }
        },
        {
          id: 'cc-handwash', topic: 'Handwashing at the right times', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do staff wash their hands properly before handling food, after touching raw food, after breaks and the toilet, after bins and after cleaning?',
          why: 'Hands carry bacteria from raw food, toilets and bins straight onto food. Gloves and hand gels do not replace handwashing.',
          fix: 'Train everyone in the handwashing method in {packShort}, put a handwashing poster above the basin, and watch for it during service. If gloves are used, wash hands before putting them on and change them between raw and ready-to-eat food.',
          src: { ew: [['sfbb', 'Cleaning: Handwashing (When to wash your hands, Think twice: gloves)']], sc: [['cooksafe', 'House Rules: Personal Hygiene (Hand Washing, Effective Hand Washing Technique)']] }
        },
        {
          id: 'cc-clothes', topic: 'Work clothes, jewellery and hair', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Do staff wear clean work clothes, take off watches and jewellery (apart from a plain wedding band) and keep hair tied back when preparing food?',
          why: 'Clothes, jewellery and loose hair carry dirt and bacteria and can fall into food.',
          fix: 'Provide clean work clothes and aprons, ask staff to change into them at work, and make "no watches or jewellery, hair tied back" part of the first-day briefing. A hat or hairnet is good practice.',
          src: { ew: [['sfbb', 'Cross-contamination: Personal hygiene and fitness to work']], sc: [['cooksafe', 'House Rules: Personal Hygiene (Personal Cleanliness, Protective Clothing)']] }
        },
        {
          id: 'cc-habits', topic: 'Cuts, smoking and eating', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Are cuts and sores covered with a brightly coloured waterproof dressing, and do staff avoid smoking, vaping, eating or chewing gum while handling food?',
          why: 'Cuts carry bacteria, and touching the face or mouth moves bacteria to hands and then to food. A coloured dressing is easy to spot if it falls into food.',
          fix: 'Keep blue or brightly coloured waterproof plasters in the first aid kit and give staff a set place to eat and smoke away from food areas.',
          src: { ew: [['sfbb', 'Cross-contamination: Personal hygiene and fitness to work']], sc: [['cooksafe', 'House Rules: Personal Hygiene (Personal Cleanliness)']] }
        },
        {
          id: 'cc-cloths', topic: 'Cloths', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Do you use disposable cloths for wiping surfaces, or, where cloths are reused, wash and disinfect them between tasks and not just when they look dirty?',
          why: 'Cloths can be one of the top causes of cross-contamination in a kitchen. A dirty cloth spreads bacteria and allergens to every surface it wipes.',
          fix: 'Use disposable cloths for surfaces and spills where you can, and keep a good supply. Wash reusable cloths on a hot cycle (90°C) or wash them and then disinfect them, and give dirty cloths a set place until they are washed.',
          src: { ew: [['sfbb', 'Cross-contamination: Cloths']], sc: [['cooksafe', 'House Rules: Cleaning (Cleaning materials and equipment)']] }
        },
        {
          id: 'cc-allergy-prep', topic: 'Allergen cross-contact', severity: 1, element: 'handling', basis: 'law', mock: true,
          q: 'When you make a dish for a customer with an allergy, do you clean the surfaces and equipment first, wash hands, and use separate boards and utensils?',
          why: 'Allergens are not removed by cooking. A trace from a shared board, utensil or frying oil can cause a serious reaction.',
          fix: 'Write a short routine for allergy orders: clean down, wash hands, use clean equipment and fresh ingredients. Do not fry allergen-free food in oil used for battered or breaded food. If a mistake is made, start the dish again rather than picking the ingredient out.',
          src: { ew: [['sfbb', 'Cross-contamination: Food hypersensitivity'], ['fsaAllergen', 'Section 5.2: Avoiding allergen cross-contamination']], sc: [['fssAllergen', 'Managing food allergens'], ['cooksafe', 'House Rules: Allergen Management']] }
        },
        {
          id: 'cc-chemicals', topic: 'Chemicals', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Are cleaning chemicals and pest control products clearly labelled, used as the label says and stored away from food?',
          why: 'Chemicals that get into food can poison customers. Pest baits and sprays are likely to be poisonous to people.',
          fix: 'Give chemicals their own labelled shelf or cupboard away from food, keep them in their original containers, and check the label says the product is suitable for food contact surfaces.',
          src: { ew: [['sfbb', 'Cross-contamination: Physical and chemical contamination; Pest control (Think twice)']], sc: [['cooksafe', 'House Rules: Cleaning (Cleaning chemicals)']] }
        },
        {
          id: 'cc-physical', topic: 'Physical contamination', severity: 3, element: 'handling', basis: 'guidance',
          q: 'Is food kept covered, packaging and string thrown away as soon as it is removed, and damaged equipment or chipped crockery repaired or replaced?',
          why: 'Glass, packaging, loose parts and chips of crockery can end up in food.',
          fix: 'Cover food in storage and during preparation, clear packaging as you go, throw away chipped or cracked dishes, and consider a no-glass rule in the kitchen.',
          src: { ew: [['sfbb', 'Cross-contamination: Physical and chemical contamination; Maintenance']], sc: [['cooksafe', 'House Rules: Maintenance; Stock Control (food protection)']] }
        }
      ]
    },
    {
      id: 'cleaning', file: 'cleaning.html', title: 'Cleaning',
      h1: 'Cleaning self-audit',
      sfbb: 'SFBB: Cleaning, with Pest control and Maintenance', cooksafe: 'CookSafe: Cleaning, Pest Control, Waste Control and Maintenance',
      summary: 'Cleaning schedule, clear and clean as you go, two-stage cleaning, disinfectant standards, dishwashing, pest control, maintenance and waste.',
      intro: 'Effective cleaning gets rid of harmful bacteria, viruses and allergens and discourages pests. These questions follow the Cleaning safe methods in SFBB and the Pest control and Maintenance methods that sit alongside them.',
      element: 'structure',
      questions: [
        {
          id: 'cl-schedule', topic: 'Written cleaning schedule', severity: 2, element: 'structure', basis: 'guidance', mock: true,
          q: 'Do you have a written cleaning schedule that says what is cleaned, how, with which chemical and how often?',
          why: 'A schedule means staff know what to clean, when and how, and it shows what you do.',
          fix: 'Walk round the premises and list everything that needs cleaning. For each item write the method, the chemical and its dilution, the contact time and how often. The {diary} has a schedule you can fill in. Put it on the wall.',
          src: { ew: [['sfbb', 'Cleaning: Your cleaning schedule']], sc: [['cooksafe', 'House Rules: Cleaning (Cleaning Schedule)']] }
        },
        {
          id: 'cl-followed', topic: 'Schedule followed and checked', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Have staff been trained on the cleaning schedule, and does someone check that the cleaning has actually been done?',
          why: 'A schedule nobody follows does not keep the kitchen clean. Checking it is part of your opening and closing checks.',
          fix: 'Walk each new starter through the schedule, add "cleaning done as per the schedule" to your opening and closing checks, and review the schedule when something is missed.',
          src: { ew: [['sfbb', 'Cleaning: Your cleaning schedule; Management: Opening and closing checks']], sc: [['cooksafe', 'House Rules: Cleaning (Monitoring and Corrective Action, Training)']] }
        },
        {
          id: 'cl-two-stage', topic: 'Two-stage clean', severity: 1, element: 'structure', basis: 'guidance', mock: true,
          q: 'Do you clean and disinfect in two stages: first remove grease and dirt, then apply disinfectant and leave it for the full contact time on the label?',
          why: 'Disinfectant only works on a surface that is already clean, and only if it is left on for the contact time. This matters most after raw food and before ready-to-eat food.',
          fix: 'Train staff in the two-stage clean: clean with hot soapy water or a cleaning product, rinse, then disinfect for the contact time the manufacturer gives. If you use a sanitiser, use it once to clean and again to disinfect.',
          src: { ew: [['sfbb', 'Cleaning: Cleaning effectively']], sc: [['cooksafe', 'House Rules: Cleaning (methods for cleaning and disinfection)']] }
        },
        {
          id: 'cl-standard', topic: 'Disinfectant standard', severity: 1, element: 'structure', basis: 'guidance', mock: true,
          q: 'Do your disinfectants or sanitisers meet BS EN 1276 or BS EN 13697, and do staff know the dilution and contact time?',
          why: 'A product that does not meet one of these standards, or is diluted wrongly, may not reduce bacteria to safe levels.',
          fix: 'Check the label or ask your supplier for the BS EN 1276 or BS EN 13697 number. Keep the product information with your cleaning schedule and write the dilution and contact time next to each task.',
          src: { ew: [['sfbb', 'Cleaning: Cleaning effectively; Your cleaning schedule (cleaning terms)']], sc: [['cooksafe', 'House Rules: Cleaning (difference between cleaning and disinfection)']] }
        },
        {
          id: 'cl-as-you-go', topic: 'Clear and clean as you go', severity: 2, element: 'structure', basis: 'guidance',
          q: 'Do staff clear and clean as they go: wiping spills straight away, clearing dirty equipment and cleaning work surfaces between tasks?',
          why: 'Clear, clean surfaces stop dirt building up and stop bacteria and allergens spreading from used equipment to food.',
          fix: 'Make "clear and clean as you go" a house rule, keep clean cloths and sanitiser at each station, and clean then disinfect a surface after any spill from raw food.',
          src: { ew: [['sfbb', 'Cleaning: Clear and clean as you go']], sc: [['cooksafe', 'House Rules: Cleaning']] }
        },
        {
          id: 'cl-touch', topic: 'Frequently touched items', severity: 2, element: 'structure', basis: 'guidance',
          q: 'Are frequently touched items such as taps, door and fridge handles, switches, can openers, scales and probes cleaned and disinfected regularly?',
          why: 'Dirt and bacteria pass from these items to hands and then to food.',
          fix: 'List these items on your cleaning schedule with a frequency, and include them in your closing clean.',
          src: { ew: [['sfbb', 'Cleaning: Cleaning effectively (high priority cleaning); Your cleaning schedule']], sc: [['cooksafe', 'House Rules: Cleaning (What needs to be cleaned and disinfected)']] }
        },
        {
          id: 'cl-dishes', topic: 'Dishwashing', severity: 2, element: 'structure', basis: 'guidance',
          q: 'Is equipment washed in a dishwasher that is not overloaded and is serviced, or, without one, in hot soapy water with raw and ready-to-eat items kept apart?',
          why: 'A dishwasher cleans and disinfects at high temperature, but not when overloaded. Washing raw and ready-to-eat items together in a sink spreads bacteria.',
          fix: 'Load the dishwasher as the manufacturer says and have it serviced. If you wash by hand, use separate sinks for raw and ready-to-eat equipment, or change the water and clean and disinfect the sink and taps between them. Let items dry naturally.',
          src: { ew: [['sfbb', 'Cleaning: Cleaning effectively (high priority cleaning)']], sc: [['cooksafe', 'House Rules: Cleaning (Dishwasher, Twin sink)']] }
        },
        {
          id: 'cl-fridges', topic: 'Cleaning fridges', severity: 3, element: 'structure', basis: 'guidance',
          q: 'Are fridges and freezers cleaned and disinfected regularly, with the food moved to another fridge or a cool place while you do it?',
          why: 'A dirty fridge spreads bacteria to food, and food left out at room temperature while you clean can let bacteria grow.',
          fix: 'Clean fridges when they hold little food, move the food to another fridge or cool box, wash and disinfect shelves, and clean door seals and handles.',
          src: { ew: [['sfbb', 'Cleaning: Cleaning effectively; Your cleaning schedule (example: fridge)']], sc: [['cooksafe', 'House Rules: Cleaning (Cleaning Schedule)']] }
        },
        {
          id: 'cl-pests', topic: 'Pest checks', severity: 1, element: 'structure', basis: 'guidance', mock: true,
          q: 'Do you check regularly, inside, outside and in deliveries, for signs of pests such as droppings, gnawed packaging, smear marks or insects?',
          why: 'Pests carry harmful bacteria. Food, packaging or surfaces they touch are no longer safe.',
          fix: 'Add a pest check to your opening checks and extra checks, reject deliveries with signs of pests, and call a pest contractor straight away if you find signs of an infestation. Throw away any food pests may have touched.',
          src: { ew: [['sfbb', 'Cross-contamination: Pest control']], sc: [['cooksafe', 'House Rules: Pest Control (Checking and Inspection)']] }
        },
        {
          id: 'cl-pest-records', topic: 'Pest records and contractor', severity: 2, element: 'management', basis: 'guidance',
          q: 'Are your pest checks written down, and if you use a pest contractor, do you keep their visit reports and act on what they recommend?',
          why: 'Records show the checks happen and that problems were dealt with.',
          fix: 'Note pest checks in your {diary}. If you have a contractor, keep their contact details and reports, and note when you carried out their action points.',
          src: { ew: [['sfbb', 'Cross-contamination: Pest control (Manage it)']], sc: [['cooksafe', 'House Rules: Pest Control (Pest Control Contractor, Monitoring)']] }
        },
        {
          id: 'cl-repair', topic: 'Condition and maintenance', severity: 2, element: 'structure', basis: 'guidance', mock: true,
          q: 'Are walls, floors, ceilings and work surfaces smooth, easy to clean and in good repair, with damage, extractor fans and filters dealt with promptly?',
          why: 'Damaged surfaces are hard to clean, attract pests and let bacteria collect.',
          fix: 'Walk round regularly looking for damp or chipped plaster, broken tiles and holes, and fix them as soon as you can. Check extractor fans and filters are working and free from grease. Plan regular servicing.',
          src: { ew: [['sfbb', 'Cross-contamination: Maintenance']], sc: [['cooksafe', 'House Rules: Maintenance (Premises Structure, Equipment)']] }
        },
        {
          id: 'cl-waste', topic: 'Food waste', severity: 3, element: 'structure', basis: 'guidance',
          q: 'Is food waste kept in bins with close-fitting lids, removed regularly and stored away from food preparation, with the bin area cleaned?',
          why: 'Waste and open bins attract pests and can contaminate food.',
          fix: 'Use lidded bins, empty them often, keep the waste area clean and disinfected, and use strainers in sinks so food does not block the drains.',
          src: { ew: [['sfbb', 'Cleaning: Clear and clean as you go (Managing food waste); Cross-contamination: Pest control']], sc: [['cooksafe', 'House Rules: Waste Control']] }
        }
      ]
    },
    {
      id: 'chilling', file: 'chilling.html', title: 'Chilling',
      h1: 'Chilling self-audit',
      sfbb: 'SFBB: Chilling', cooksafe: 'CookSafe: Temperature Control and Stock Control',
      summary: 'Fridge temperatures and checks, chilled deliveries, date labels, cooling hot food, rice, defrosting, freezing and chilled display.',
      intro: 'Chilling food properly stops harmful bacteria from growing. These questions follow the Chilling safe methods in SFBB: chilled storage and display, chilling down hot food, defrosting and freezing.',
      element: 'handling',
      questions: [
        {
          id: 'ch-temp', topic: 'Fridge temperature', severity: 1, element: 'handling', basis: 'law', mock: true,
          q: 'Do your fridges and chilled displays keep food at 8°C or below, and are they set to run at 5°C or below?',
          why: 'Keeping chilled food at 8°C or below is a legal requirement in England, Wales and Northern Ireland. The FSA recommends setting fridges at 5°C or below.',
          fix: 'Set every fridge and chilled display to 5°C or below. If one cannot hold 8°C, move the food to other equipment or a cold area and get the unit repaired or replaced.',
          sc: {
            basis: 'guidance',
            why: 'CookSafe says a food temperature of 8°C or below controls the growth of most bacteria, and recommends running fridges and chills at 5°C or below.'
          },
          src: { ew: [['sfbb', 'Chilling: Chilled storage and displaying chilled food (Check it); Management: Prove it']], sc: [['cooksafe', 'House Rules: Temperature Control (Refrigeration)']] }
        },
        {
          id: 'ch-checks', topic: 'Daily temperature checks', severity: 2, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do you check fridge, chilled display and freezer temperatures at least once a day, starting with your opening checks, and check the built-in display against a thermometer or probe from time to time?',
          why: 'A daily check catches a failing fridge early. The built-in display or dial should be checked regularly against a thermometer or probe.',
          fix: 'Add fridge and freezer temperatures to your opening checks. Now and then, probe between packs of chilled food to confirm the display is right.',
          sc: {
            q: 'Do you check fridge, chill, cold display and freezer temperatures at the start of the working day and again later in the day, and check built-in displays against a digital thermometer?',
            why: 'CookSafe advises checking cold equipment at the start of the day and at another point in the day. Built-in displays show air temperature and should be checked with a thermometer.',
            fix: 'Write your check times into your Temperature Control House Rules and record them on the Cold Food Record or All-in-One Record. Check the warmest part of the unit, not straight after the door has been open.'
          },
          src: { ew: [['sfbb', 'Chilling: Chilled storage and displaying chilled food (Check it); Management: Opening and closing checks']], sc: [['cooksafe', 'House Rules: Temperature Control (Cold Temperature Monitoring)']] }
        },
        {
          id: 'ch-deliveries', topic: 'Chilled and frozen deliveries', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'When chilled and frozen deliveries arrive, do you check they are cold enough, within date and undamaged, and put them away straight away?',
          why: 'If food arrives warm, out of date or damaged, it may not be safe however well you store it afterwards.',
          fix: 'Train whoever takes deliveries to check temperature, use-by dates and packaging, to reject anything that fails, and to put chilled and frozen food away first. Note problems in the {diary}.',
          src: { ew: [['sfbb', 'Management: Stock control; Suppliers and contractors; Chilling: Freezing']], sc: [['cooksafe', 'House Rules: Temperature Control (Purchase, Delivery); Stock Control']] }
        },
        {
          id: 'ch-labels', topic: 'Date labels on prepared food', severity: 2, element: 'handling', basis: 'guidance', mock: true,
          q: 'Are dishes you prepare or cook, and food you open, labelled so staff know when to use it or throw it away?',
          why: 'Ready-to-eat food has a limited life. SFBB says high-risk ready-to-eat food should be kept for a maximum of 3 days in total (day of cooking or opening plus 2) unless you have evidence it is safe for longer.',
          fix: 'Use day labels or stickers with the date made or opened and the use-by date, follow the manufacturer\'s storage instructions, and check labels at closing.',
          sc: {
            why: 'High-risk food that is prepared on the premises, or taken out of its packaging, needs a suitable use-by date so it is not kept too long.',
            fix: 'Label high-risk food you prepare, or take out of its packaging, with a use-by date based on the manufacturer\'s instructions, and check labels as part of your stock control.'
          },
          src: { ew: [['sfbb', 'Chilling: Chilled storage and displaying chilled food; Cooking: Ready-to-eat food']], sc: [['cooksafe', 'House Rules: Stock Control']] }
        },
        {
          id: 'ch-cooling', topic: 'Cooling hot food', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do you cool hot food as quickly as possible before it goes in the fridge, for example by dividing it into smaller portions, spreading it on trays, standing pans in cold water or using a blast chiller?',
          why: 'Harmful bacteria grow in food that is left to cool slowly. Large, solid batches are the hardest to cool.',
          fix: 'Cool in small portions or shallow trays, stir while cooling, and avoid cooking large batches in advance unless you need to. To find your fastest method, probe the same food at regular intervals using each option once.',
          src: { ew: [['sfbb', 'Chilling: Chilling down hot food']], sc: [['cooksafe', 'House Rules: Temperature Control (Cooling)']] }
        },
        {
          id: 'ch-rice', topic: 'Cooked rice', severity: 1, element: 'handling', basis: 'guidance',
          q: 'Is cooked rice either kept hot until it is served, or cooled quickly and kept in the fridge and used within a day?',
          why: 'Rice can contain spores that survive cooking. If cooked rice is left at room temperature they multiply and make toxins that reheating does not remove.',
          fix: 'Cool rice quickly by dividing it, spreading it on a clean tray or running it under clean, drinking-quality cold water, then refrigerate. SFBB says cooked rice should only be kept for 1 day once prepared.',
          src: { ew: [['sfbb', 'Cooking: Foods that need extra care (Rice); Ready-to-eat food']], sc: [['cooksafe', 'House Rules: Temperature Control (Cooling)'], ['sfbb', 'Cooking: Foods that need extra care (Rice). FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'ch-defrost', topic: 'Defrosting', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Do you defrost food safely, ideally in the fridge, and check it is fully defrosted (no ice crystals, flexible joints in birds) before cooking?',
          why: 'Food that is still partly frozen may be cooked outside and not in the centre. Liquid from defrosting raw meat can spread bacteria.',
          fix: 'Plan ahead and defrost in the fridge, in a covered container below ready-to-eat food. Other options are cold running water with the food in a sealed container, or the microwave defrost setting. Check with your hand or a skewer before cooking.',
          src: { ew: [['sfbb', 'Chilling: Defrosting']], sc: [['cooksafe', 'House Rules: Temperature Control (Preparation); Cross Contamination Prevention (Preparation)']] }
        },
        {
          id: 'ch-freeze', topic: 'Freezing', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Do you freeze food promptly (as soon as it is delivered, prepared or properly cooled), in containers or freezer bags labelled with the date it was frozen, in freezers at -18°C or below?',
          why: 'The longer you wait before freezing, the more time bacteria have to grow. Without a date, older stock gets left behind.',
          fix: 'Freeze in small portions, label with the name and date frozen, and check freezers as part of your opening checks.',
          src: { ew: [['sfbb', 'Chilling: Freezing; Management: Prove it; Stock control']], sc: [['cooksafe', 'House Rules: Temperature Control (Freezing, Storage)']] }
        },
        {
          id: 'ch-display', topic: 'Chilled food on display', severity: 2, element: 'handling', basis: 'law',
          q: 'If chilled food is put out of the fridge for display (for example a buffet), do you record the time and use the 4-hour rule only once? (Answer Yes if you never display chilled food out of the fridge.)',
          why: 'Food can be out of chilled storage for up to four hours, once. After that it must be thrown away.',
          fix: 'Label food with the time it came out of the fridge, put out small amounts and use them up before adding more. Put food back in the fridge within four hours or throw it away.',
          sc: {
            basis: 'guidance',
            q: 'Is chilled food that is served cold kept under refrigeration until it is served, and out of the fridge for the shortest time possible?',
            why: 'CookSafe says chilled food served cold should be kept under refrigeration at your specified temperature before service.',
            fix: 'Use chilled display equipment, put out small amounts at a time, and write your time limit for food out of refrigeration into your Temperature Control House Rules.'
          },
          src: { ew: [['sfbb', 'Chilling: Chilled storage and displaying chilled food (Think twice: 4 hour rule)']], sc: [['cooksafe', 'House Rules: Temperature Control (Service and delivery to customers)']] }
        },
        {
          id: 'ch-prep-time', topic: 'Time out of the fridge during prep', severity: 2, element: 'handling', basis: 'guidance',
          q: 'During preparation, is chilled food kept out at room temperature for the shortest time, for example by preparing small batches one at a time?',
          why: 'Bacteria grow quickly in chilled food left on the bench.',
          fix: 'Take out only what you need for each batch and return the rest to the fridge straight away.',
          src: { ew: [['sfbb', 'Chilling: Chilled storage and displaying chilled food (Think twice)']], sc: [['cooksafe', 'House Rules: Temperature Control (Preparation)']] }
        },
        {
          id: 'ch-breakdown', topic: 'Fridge or freezer breakdown', severity: 3, element: 'management', basis: 'guidance',
          q: 'Do staff know what to do if a fridge or freezer breaks down: move food to other equipment or a cold area, and get advice if nobody knows how long it has been off?',
          why: 'Quick action saves food and stops unsafe food being served.',
          fix: 'Write the steps down, include the engineer\'s number on your contacts list, and contact the environmental health team at your local council if you do not know how long the unit was off.',
          src: { ew: [['sfbb', 'Chilling: Chilled storage and displaying chilled food; Freezing (What to do if things go wrong)']], sc: [['cooksafe', 'House Rules: Maintenance (Equipment); Temperature Control (Corrective Action)']] }
        }
      ]
    },
    {
      id: 'cooking', file: 'cooking.html', title: 'Cooking',
      h1: 'Cooking self-audit',
      sfbb: 'SFBB: Cooking', cooksafe: 'CookSafe: Temperature Control (cooking, reheating, hot holding)',
      summary: 'Safe core temperatures, probe use and checks, reheating, hot holding, rare meat and foods that need extra care.',
      intro: 'Cooking food properly kills harmful bacteria. These questions follow the Cooking safe methods in SFBB: cooking safely, foods that need extra care, reheating, checking your menu, hot holding and acrylamide.',
      element: 'handling',
      questions: [
        {
          id: 'co-core', topic: 'Safe core temperature', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do you make sure food is cooked to a safe core temperature, such as 75°C for at least 30 seconds, or an equivalent like 70°C for 2 minutes or 65°C for 10 minutes?',
          why: 'Thorough cooking kills harmful bacteria. SFBB gives these time and temperature combinations: 80°C for 6 seconds, 75°C for 30 seconds, 70°C for 2 minutes, 65°C for 10 minutes, 60°C for 45 minutes.',
          fix: 'Pick the checks that suit each dish on your menu (SFBB "Checking your menu"), probe the centre or thickest part, and record some of your checks.',
          sc: {
            q: 'Do you make sure food is cooked to a core temperature of 75°C or above, or held at a lower temperature for long enough, such as 70°C for 2 minutes?',
            why: 'CookSafe says cooking to a core temperature of 75°C or above destroys harmful bacteria, and lower temperatures work if held long enough: 70°C for 2 minutes, 65°C for 10 minutes, 60°C for 45 minutes.',
            fix: 'Set your cooking Critical Limits in your Temperature Control House Rules, probe the centre or thickest part, and record checks on the Hot Temperature Record.'
          },
          src: { ew: [['sfbb', 'Cooking: Cooking safely (Prove it); Checking your menu']], sc: [['cooksafe', 'House Rules: Temperature Control (Cooking); HACCP Charts: Cooking']] }
        },
        {
          id: 'co-probe', topic: 'Probing the right foods', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do you probe the centre or thickest part of higher-risk dishes (whole birds, rolled joints, burgers, sausages, stews and large batches) with a clean, disinfected probe?',
          why: 'These are the dishes where bacteria can survive inside if cooking falls short. A dirty probe can itself spread bacteria.',
          fix: 'Keep probe wipes next to the probe, check whole birds between the leg and breast, and check large dishes in several places.',
          src: { ew: [['sfbb', 'Cooking: Cooking safely (Check it); Management: Prove it']], sc: [['cooksafe', 'House Rules: Temperature Control (Hot Temperature Monitoring)']] }
        },
        {
          id: 'co-probe-check', topic: 'Probe accuracy', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Do you check your probe regularly, for example once a month, in iced water (-1°C to 1°C) and boiling water (99°C to 101°C)?',
          why: 'If the probe is wrong, every temperature check you make is wrong too.',
          fix: 'Do the iced and boiling water check on a set day each month, write down the readings, and replace or send back any probe outside the range.',
          src: { ew: [['sfbb', 'Management: Prove it (Checking your probe)']], sc: [['cooksafe', 'Records: Monthly Probe Thermometer Check']] }
        },
        {
          id: 'co-reheat', topic: 'Reheating', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'When you reheat food, is it reheated only once, until steaming hot right through and to a safe core temperature (the same as cooking, for example 75°C for 30 seconds)?',
          why: 'Reheating means cooking again, not just warming up. It must kill any bacteria that grew after the food was first cooked.',
          fix: 'Preheat the equipment, stir food in the microwave, probe in several places for cold spots, and put reheated food straight into hot holding or serve it. Never put food into hot holding to reheat it.',
          sc: {
            basis: 'law',
            q: 'When you reheat food, is it reheated only once to a core temperature of at least 82°C (or, where that would spoil the food, a safe alternative such as 70°C for 2 minutes)?',
            why: 'CookSafe says food that has been heated before must be reheated to 82°C, which in some cases is the legally required temperature in Scotland.',
            fix: 'Write 82°C into your Temperature Control House Rules as the reheating Critical Limit, probe the centre, and record it on the Hot Temperature Record.'
          },
          src: { ew: [['sfbb', 'Cooking: Reheating; Cooking safely (Prove it)']], sc: [['cooksafe', 'House Rules: Temperature Control (Reheating)']] }
        },
        {
          id: 'co-hot-hold', topic: 'Hot holding at 63°C', severity: 1, element: 'handling', basis: 'law', mock: true,
          q: 'Is hot food kept at 63°C or above until it is served, in preheated equipment, and checked with a probe?',
          why: 'Keeping hot food at or above 63°C is a legal requirement. Below that, bacteria can grow.',
          fix: 'Preheat the bain-marie or hot cabinet, probe food in hot holding during service, and if a dish has dropped below 63°C, reheat it once and put it back, or cool it quickly, or throw it away.',
          sc: {
            basis: 'guidance',
            q: 'Is hot food kept above 63°C until it is served, in preheated equipment, and checked with a probe?',
            why: 'CookSafe says food held hot before serving must be kept above 63°C, which controls the growth of bacteria.',
            fix: 'Preheat the bain-marie or hot cabinet, set a time limit for each batch, and probe food during service as a back-up to the equipment dial. Record checks on the Hot Holding Record.'
          },
          src: { ew: [['sfbb', 'Cooking: Hot holding; Management: Prove it']], sc: [['cooksafe', 'House Rules: Temperature Control (Hot holding)']] }
        },
        {
          id: 'co-hold-only', topic: 'Hot holding is not for cooking', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Is hot holding equipment used only for food that is already cooked or reheated and steaming hot, never to cook or reheat it?',
          why: 'Hot holding equipment is not designed to heat food up, so food put in cold may never get hot enough.',
          fix: 'Cook or reheat first, check it is steaming hot, then transfer it. Display hot food out of hot holding for no more than two hours, once.',
          sc: {
            fix: 'Cook or reheat first, check it is steaming hot, then transfer it to preheated equipment as soon as possible.'
          },
          src: { ew: [['sfbb', 'Cooking: Hot holding (Think twice); Reheating']], sc: [['cooksafe', 'House Rules: Temperature Control (Hot holding)']] }
        },
        {
          id: 'co-rare', topic: 'Rare meat', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'If you serve beef or lamb rare, is it only whole cuts (steaks, whole joints) with every outside surface fully cooked, and never pork, rolled joints or liver served pink?',
          why: 'Whole cuts only have bacteria on the outside. Rolled joints, minced meat and liver can have bacteria inside, so they must be cooked through.',
          fix: 'Seal all surfaces of rare whole cuts, cook pork, rolled joints, sausages and burgers to a safe temperature in the centre, and cook liver for pâté or parfait until no pink is left. If you want to serve burgers less than thoroughly cooked, speak to the environmental health team at your local council first.',
          src: { ew: [['sfbb', 'Cooking: Cooking safely; Foods that need extra care (other foods that need extra care); Checking your menu']], sc: [['cooksafe', 'House Rules: Temperature Control (Cooking)']] }
        },
        {
          id: 'co-extra-care', topic: 'Eggs, pulses and shellfish', severity: 2, element: 'handling', basis: 'law',
          q: 'Do you use British Lion (or equivalent) or pasteurised eggs for lightly cooked egg dishes, soak and cook dried pulses as instructed, and keep shellfish labels for 60 days?',
          why: 'Eggs can carry harmful bacteria, dried pulses contain natural toxins unless soaked and cooked properly, and keeping shellfish labels for 60 days is a legal requirement for tracing.',
          fix: 'Check your egg supplier, follow the pack instructions for pulses, and keep shellfish labels in a dated envelope or folder.',
          sc: {
            basis: 'guidance',
            q: 'Do you use pasteurised eggs for raw or lightly cooked egg dishes where needed, soak and cook dried pulses as instructed, and keep shellfish labels on file?',
            why: 'Eggs can carry harmful bacteria and dried pulses contain natural toxins unless soaked and cooked properly. Shellfish labels help you trace a supplier if something goes wrong.',
            fix: 'CookSafe advises caterers cooking for vulnerable people to use pasteurised eggs for raw or lightly cooked dishes. Follow the pack instructions for pulses and keep shellfish labels on file.'
          },
          src: { ew: [['sfbb', 'Cooking: Foods that need extra care']], sc: [['cooksafe', 'HACCP Charts: Cooking (advice on eggs)'], ['sfbb', 'Cooking: Foods that need extra care. FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'co-liquids', topic: 'Soups, sauces and stews', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Are liquid dishes such as soups, sauces, stews and gravy brought to the boil or simmered, stirred often, and checked in several places?',
          why: 'Liquid dishes can have cold spots. Stirring makes sure the whole dish reaches a safe temperature.',
          fix: 'Stir before probing, check large batches in more than one place, and record a sample of checks.',
          src: { ew: [['sfbb', 'Cooking: Cooking safely (Check it)']], sc: [['cooksafe', 'House Rules: Temperature Control (Hot Temperature Monitoring)']] }
        },
        {
          id: 'co-equipment', topic: 'Preheating and servicing equipment', severity: 3, element: 'structure', basis: 'guidance',
          q: 'Do you preheat ovens and grills before cooking, and keep cooking and hot holding equipment serviced and working properly?',
          why: 'Food cooked in equipment that has not preheated, or is faulty, may not reach a safe temperature in the usual time.',
          fix: 'Preheat as the manufacturer says, report faults straight away, and use other equipment until a fault is fixed.',
          src: { ew: [['sfbb', 'Cooking: Cooking safely; Cross-contamination: Maintenance']], sc: [['cooksafe', 'House Rules: Maintenance (Equipment)']] }
        },
        {
          id: 'co-special', topic: 'Specialist processes and foods', severity: 2, element: 'management', basis: 'guidance',
          q: 'If you use sous vide, vacuum packing, low-temperature cooking, curing, smoking or fermenting, or serve sushi, carpaccio, tartare or liver parfait, can you show how you make it safely? (Answer Yes if you do none of these.)',
          why: 'These processes and foods fall outside the standard safe methods, so you must be able to show they are safe.',
          fix: 'Write down the method, the critical temperatures and times and how you check them, and ask the environmental health team at your local council for guidance before you rely on it.',
          src: { ew: [['sfbb', 'Cooking: Foods that need extra care (other foods that need extra care)']], sc: [['cooksafe', 'Introduction: adapting CookSafe to your business'], ['sfbb', 'Cooking: Foods that need extra care. FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'co-acrylamide', topic: 'Acrylamide', severity: 3, element: 'handling', basis: 'law',
          q: 'If you fry potatoes or bake or toast bread and bakery products, do you take practical steps to keep acrylamide down, such as cooking to a golden yellow colour or lighter? (Answer Yes if you cook none of these.)',
          why: 'If you cook these foods you must put in place practical steps to reduce acrylamide, a chemical that forms at high temperatures.',
          fix: 'Fry chips to golden yellow or lighter with the oil ideally below 175°C, fill baskets only half way, skim and change oil as needed, and do not over-toast or burn.',
          src: { ew: [['sfbb', 'Cooking: Acrylamide']], sc: [['cooksafe', 'House Rules: Acrylamide Management']] }
        }
      ]
    },
    {
      id: 'management', file: 'management.html', title: 'Management',
      h1: 'Management self-audit',
      sfbb: 'SFBB: Management and the diary', cooksafe: 'CookSafe: Training, Personal Hygiene, Stock Control and Records',
      summary: 'Your written system, opening and closing checks, the diary, regular reviews, training and supervision, staff illness, suppliers, stock, complaints and recalls.',
      intro: 'Managing your business effectively is vital for food safety, and it is what an officer looks at to judge confidence in management. These questions follow the Management safe methods and the diary in SFBB, including staff training.',
      element: 'management',
      questions: [
        {
          id: 'mg-system', topic: 'Written food safety system', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'Have you completed {pack} for everything you do, and does it still match how your kitchen works today?',
          why: 'The law says you must put in place, follow and keep up to date food safety procedures based on HACCP principles. It is an offence not to have them.',
          fix: 'Work through the pack one section at a time, fill in every safe method that applies, and update it whenever your menu, equipment or processes change.',
          sc: {
            why: 'CookSafe says every food business has a basic legal responsibility to have a food safety management system based on HACCP principles.',
            fix: 'Write your House Rules for each section of CookSafe that applies, keep them up to date, and update your Action Plan when you finish.'
          },
          src: { ew: [['sfbb', 'How to use this pack: How does this pack help me comply with the law?']], sc: [['cooksafe', 'House Rules: Allergen Management (Step 1); Introduction']] }
        },
        {
          id: 'mg-open-close', topic: 'Opening and closing checks', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Do you do opening and closing checks every day, such as fridges working, staff fit for work, surfaces clean, soap and hot water at basins, probe working; food covered and labelled, use-by food thrown away, waste out?',
          why: 'Daily checks keep the basic standards in place every time you open and close.',
          fix: 'Use the opening and closing check lists in the {diary}, add your own checks, and tick them off each day.',
          sc: {
            fix: 'Write daily checks into your House Rules and record them on the CookSafe All-in-One Record or Weekly Record.'
          },
          src: { ew: [['sfbb', 'Management: Opening and closing checks']], sc: [['cooksafe', 'Records: All-in-One Record, Weekly Record']] }
        },
        {
          id: 'mg-diary', topic: 'Daily diary', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Is the {diary} filled in and signed, with anything that went wrong and what you did about it?',
          why: 'As a minimum, SFBB says the diary is filled in every day. It is how you show that problems were spotted and dealt with.',
          fix: 'Keep the diary where the person in charge signs it at close, and write a line whenever something goes wrong and what you did.',
          sc: {
            why: 'CookSafe uses the Weekly Record to show your House Rules were monitored and to record any corrective action.',
            fix: 'Fill in the Weekly Record each week, noting problems and the corrective action you took.'
          },
          src: { ew: [['sfbb', 'How to use the diary; Management: Training and supervision (Manage it)']], sc: [['cooksafe', 'Records: Weekly Record; House Rules (Monitoring, Corrective Action)']] }
        },
        {
          id: 'mg-review', topic: 'Regular review', severity: 2, element: 'management', basis: 'guidance',
          q: 'Do you do the {review}: walk round the kitchen, look back over your records, and act on anything serious or anything that went wrong three times or more?',
          why: 'Looking back finds the persistent problems that daily checks miss, and SFBB says the review is completed even when nothing has gone wrong.',
          fix: 'Book the review in the diary every four weeks. Check allergen information, suppliers, the cleaning schedule, training, probe checks and complaints, and write down what you changed.',
          sc: {
            q: 'Do you review your CookSafe system regularly, using the Review record, and update your House Rules when something changes or keeps going wrong?',
            why: 'Reviewing your system checks it still works and still matches how you run the business.',
            fix: 'Set a review date, use the CookSafe Review record, and update your House Rules and Action Plan with what you change.'
          },
          src: { ew: [['sfbb', 'Diary: 4-weekly review']], sc: [['cooksafe', 'Records: Review']] }
        },
        {
          id: 'mg-training', topic: 'Staff training and records', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Has every member of staff been trained in the safe methods for the tasks they do, with a note of what they were trained on and when?',
          why: 'Staff can only follow methods they have been shown. A training record shows who knows what.',
          fix: 'Show each person what to do, ask them questions, then ask them to show you. Record it on the staff training record in the {diary}, and give refresher training when needed. The "Working with food?" factsheet is designed for the first day.',
          sc: {
            why: 'All food handlers need instruction and training suited to their work, and staff must be supervised. CookSafe notes the regulations do not require attendance on external courses.',
            fix: 'Give "The Essentials of Food Hygiene" at induction, train staff on the House Rules for their duties, and keep an individual training record for each employee.'
          },
          src: { ew: [['sfbb', 'Management: Training and supervision; Diary: Staff training record']], sc: [['cooksafe', 'House Rules: Training']] }
        },
        {
          id: 'mg-supervision', topic: 'Supervision and cover', severity: 2, element: 'management', basis: 'guidance',
          q: 'Is food handling supervised on every shift, and when you are away, is a named, trained person responsible for the checks and the {diary}?',
          why: 'Signing off the day means confirming that staff were supervised and the methods were followed.',
          fix: 'Name the person in charge for each shift, train them on the management methods, and note in the diary who holds responsibility when you are away.',
          sc: {
            why: 'CookSafe says all staff must be properly supervised; in a one-person business, that person must have enough training to work unsupervised.',
            fix: 'Name the person in charge for each shift and make sure they know how to monitor the House Rules and record corrective action.'
          },
          src: { ew: [['sfbb', 'Management: Training and supervision (Manage it)']], sc: [['cooksafe', 'House Rules: Training (Supervision)']] }
        },
        {
          id: 'mg-illness', topic: 'Staff illness and exclusion', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'Do staff know to report diarrhoea or vomiting and stay away from food work, and do you check they have been free of symptoms for 48 hours before they return?',
          why: 'People can still carry harmful bacteria for 48 hours after symptoms stop, and spread them to food and equipment.',
          fix: 'Tell every new starter what they must report. Send anyone with symptoms home, throw away unwrapped food they handled, and check the 48 hours before they come back.',
          sc: {
            fix: 'Tell every new starter what they must report. Use the CookSafe Return to Work Questionnaire before anyone returns to food handling after illness.'
          },
          src: { ew: [['sfbb', 'Cross-contamination: Personal hygiene and fitness to work (Fitness for work)']], sc: [['cooksafe', 'House Rules: Personal Hygiene (Reporting Illness, Exclusion, Return to Work Questionnaire)']] }
        },
        {
          id: 'mg-suppliers', topic: 'Suppliers and traceability', severity: 2, element: 'management', basis: 'law', mock: true,
          q: 'Do you buy from reputable suppliers, and keep invoices or records of what you bought, who from, how much and when?',
          why: 'Keeping a record of what you bought, who from, the quantity and the date is a legal requirement, so you or an officer can trace where a food came from.',
          fix: 'Keep all invoices and receipts filed by date. Ask new suppliers whether they are registered, provide allergen information and handle food hygienically. Collect cash and carry chilled food in a clean vehicle and refrigerate it straight away.',
          sc: {
            basis: 'guidance',
            why: 'Knowing what you bought and who from lets you trace a food and keep product descriptions after unpacking. SFBB sets this out as a legal requirement in England, Wales and Northern Ireland.'
          },
          src: { ew: [['sfbb', 'Management: Suppliers and contractors; Product withdrawal and recall (Think twice)']], sc: [['cooksafe', 'House Rules: Stock Control (traceability)'], ['sfbb', 'Management: Suppliers and contractors. FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'mg-stock', topic: 'Stock control and use-by dates', severity: 1, element: 'handling', basis: 'law', mock: true,
          q: 'Do you rotate stock first in, first out, check use-by dates regularly, and throw away anything past its use-by date?',
          why: 'It is against the law to serve food after its use-by date, because it might not be safe to eat.',
          fix: 'Put new stock behind old, check dates at closing, label decanted food with its name, ingredients and date, and record stock checks.',
          sc: {
            basis: 'guidance',
            why: 'CookSafe says stored food must not be used once its use-by date has passed, and incoming food past its use-by date must not be accepted.'
          },
          src: { ew: [['sfbb', 'Management: Stock control']], sc: [['cooksafe', 'House Rules: Stock Control']] }
        },
        {
          id: 'mg-complaints', topic: 'Customer complaints', severity: 2, element: 'management', basis: 'guidance',
          q: 'Do you take every complaint seriously, find the cause (records, staff illness, other complaints), fix it and write down what you did?',
          why: 'Complaints about illness, allergic reactions or objects in food can point to a problem that needs fixing.',
          fix: 'Keep a simple complaints log, remove the same batch from sale while you investigate, tell the supplier if it may be their problem, and retrain staff where needed.',
          src: { ew: [['sfbb', 'Management: Customers']], sc: [['cooksafe', 'Records: Weekly Record (corrective action)']] }
        },
        {
          id: 'mg-recall', topic: 'Product withdrawals and recalls', severity: 2, element: 'management', basis: 'guidance',
          q: 'When a product you use is withdrawn or recalled, do you stop using it straight away, check whether it went into any dishes you have stored, and tell your staff?',
          why: 'Recalled products may contain harmful bacteria, foreign objects or allergens that are not on the label.',
          fix: 'Remove and label the product, check prepared food (including the freezer), brief staff, and ask your local council for advice if you have used it.',
          src: { ew: [['sfbb', 'Management: Product withdrawal and recall']], sc: [['cooksafe', 'House Rules: Stock Control'], ['sfbb', 'Management: Product withdrawal and recall. FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'mg-extra', topic: 'Extra checks', severity: 3, element: 'management', basis: 'guidance',
          q: 'Do you plan and record less frequent checks such as deep cleans, maintenance, dishwasher cleaning, probe checks and pest checks?',
          why: 'Some jobs are not daily but still need doing regularly. Recording them shows they happen.',
          fix: 'List your extra checks with how often each is due, and note them in the {diary} on the day you do them.',
          src: { ew: [['sfbb', 'Management: Extra checks']], sc: [['cooksafe', 'Records: Weekly Record']] }
        }
      ]
    },
    {
      id: 'allergens', file: 'allergens.html', title: 'Allergens',
      h1: 'Allergens self-audit',
      sfbb: 'SFBB: Food hypersensitivity and Managing food allergen information', cooksafe: 'CookSafe: Allergen Management',
      summary: 'The 14 allergens, written allergen information, menu and recipe changes, staff training, PPDS labels, phone and online orders and free-from claims.',
      intro: 'By law you must give customers accurate information about the 14 allergens in the food and drink you serve, and handle allergens safely in the kitchen. These questions follow the allergen safe methods in SFBB and the FSA allergen guidance.',
      element: 'management',
      questions: [
        {
          id: 'al-records', topic: 'Written allergen information', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'Do you have accurate, written allergen information for every dish and drink, covering all 14 allergens, including sauces, dressings, oils, glazes and garnishes?',
          why: 'You must tell customers if any of the 14 allergens are used as ingredients. You can only do that if you know what is in every dish.',
          fix: 'Build an allergen matrix from your recipes and product labels: celery, cereals containing gluten, crustaceans, eggs, fish, lupin, milk, molluscs, mustard, peanuts, sesame, soya, sulphur dioxide and sulphites, and tree nuts. The FSA has free allergen templates.',
          sc: {
            fix: 'Record the allergens in every dish from your recipes and product labels: celery, cereals containing gluten, crustaceans, eggs, fish, lupin, milk, molluscs, mustard, peanuts, sesame, soya, sulphur dioxide and sulphites, and tree nuts. FSS offers MenuCal, a free online tool for this.'
          },
          src: { ew: [['fsaAllergen', 'Sections 2 and 5.1: 14 allergens, allergen ingredient recording'], ['sfbb', 'Management: Managing food allergen information']], sc: [['fssAllergen', '14 major food allergens'], ['cooksafe', 'House Rules: Allergen Management']] }
        },
        {
          id: 'al-access', topic: 'How customers get the information', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'Can customers get allergen information easily: in writing (menu, chalkboard, matrix), or by asking staff with a clear sign telling them to ask?',
          why: 'For non-prepacked food you can give allergen information in writing, or verbally with a clearly visible written notice explaining how to get it.',
          fix: 'Put a sign where customers order telling them to ask about allergens, or print the information. The FSA advises that written information, supported by a conversation, works best. Naming key allergens in dish descriptions also helps.',
          sc: {
            fix: 'Make allergen information available and easy to find: in writing, or with a clear notice telling customers to ask staff. Name key allergens in dish descriptions where you can.'
          },
          src: { ew: [['fsaAllergen', 'Section 3.5: Non-prepacked (loose) foods'], ['sfbb', 'Management: Managing food allergen information']], sc: [['fssAllergen', 'Providing food allergen information to customers'], ['cooksafe', 'House Rules: Allergen Management (Communicate with customers)']] }
        },
        {
          id: 'al-changes', topic: 'Menu and recipe changes', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'When a recipe, menu item or product changes, do you update the allergen information before the dish is served?',
          why: 'Allergen information must be accurate, consistent and up to date. Out-of-date information can lead to a customer eating something they react to.',
          fix: 'Make updating the matrix part of every menu change and specials board, and check it in your opening checks ("allergen information is accurate for all items on sale").',
          src: { ew: [['sfbb', 'Management: Managing food allergen information; Opening and closing checks'], ['fsaAllergen', 'Section 5.1']], sc: [['cooksafe', 'House Rules: Allergen Management'], ['fssAllergen', 'Managing food allergens']] }
        },
        {
          id: 'al-substitutes', topic: 'Substitutes and deliveries', severity: 2, element: 'management', basis: 'guidance',
          q: 'When a delivery brings a different product or you have to substitute an ingredient, do you check its label for allergens before using it?',
          why: 'A different brand or product can contain different allergens from the one in your matrix.',
          fix: 'Train whoever takes deliveries to check substitutes, keep the label, and update the allergen information before the dish goes out.',
          src: { ew: [['sfbb', 'Management: Managing food allergen information (Deliveries); Stock control']], sc: [['cooksafe', 'House Rules: Allergen Management (Identify allergens in your business)']] }
        },
        {
          id: 'al-training', topic: 'Staff training on allergens', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'Have all staff, front of house included, been trained on allergens, and do they know where the allergen information is kept and how to answer a question?',
          why: 'Food businesses must make sure staff receive training on allergens. Staff who guess can put a customer at risk.',
          fix: 'Ask every member of staff to complete the {regulator}\'s free online food allergy training, show them where the matrix is kept, and agree a simple rule: if in doubt, check, and never guess.',
          src: { ew: [['fsaAllergen', 'Section 1'], ['sfbb', 'Management: Managing food allergen information']], sc: [['fssAllergen', 'Free allergen training for food businesses'], ['cooksafe', 'House Rules: Allergen Management (Train your staff)']] }
        },
        {
          id: 'al-orders', topic: 'Allergy orders from table to kitchen', severity: 1, element: 'handling', basis: 'guidance', mock: true,
          q: 'When a customer tells you about an allergy, is it passed to the kitchen clearly, and is the right dish taken to the right person?',
          why: 'An allergy order can be contaminated during service, and it only helps if the right meal reaches the right person.',
          fix: 'Mark allergy orders clearly on tickets or the till, have the chef confirm, keep the dish separate and covered, and have it taken to the customer by the person who took the order.',
          src: { ew: [['sfbb', 'Cross-contamination: Food hypersensitivity (Service and take away orders)']], sc: [['cooksafe', 'House Rules: Allergen Management (Manage allergen risk)']] }
        },
        {
          id: 'al-containers', topic: 'Labelled containers', severity: 2, element: 'handling', basis: 'guidance',
          q: 'Are ingredients kept in their original packaging or in labelled, closed containers, so allergen information is not lost when food is decanted?',
          why: 'Once a product is out of its packet, the only record of its allergens is the label you put on it.',
          fix: 'Label decanted ingredients with the product name and allergens, keep the original label or specification sheet, and store allergen ingredients separately where you can.',
          src: { ew: [['fsaAllergen', 'Sections 5.1 and 5.2'], ['sfbb', 'Cross-contamination: Food hypersensitivity (Storage)']], sc: [['cooksafe', 'House Rules: Stock Control (decanted food)']] }
        },
        {
          id: 'al-ppds', topic: "PPDS labels (Natasha's Law)", severity: 1, element: 'management', basis: 'law',
          q: 'If you sell food you pack on the premises before it is ordered (such as sandwiches or salads in a grab-and-go fridge), does each pack show the name of the food and a full ingredients list with allergens emphasised? (Answer Yes if you do not sell PPDS food.)',
          why: 'Food prepacked for direct sale (PPDS) must carry the name of the food and a full ingredients list with the allergens emphasised. This is known as Natasha\'s Law.',
          fix: 'Use the {regulator}\'s labelling guidance to check which of your products are PPDS, then print labels from your recipe records and check them whenever a recipe changes.',
          src: { ew: [['fsaPpds', 'Introduction to allergen labelling for PPDS food'], ['fsaAllergen', 'Section 3.4'], ['sfbb', 'Management: Managing food allergen information']], sc: [['fssAllergen', 'Providing food allergen information to customers (Prepacked for Direct Sale)']] }
        },
        {
          id: 'al-distance', topic: 'Phone and online orders', severity: 1, element: 'management', basis: 'law',
          q: 'If you take orders by phone or online, do customers get allergen information before they order and again when the food is delivered, with allergy orders clearly labelled? (Answer Yes if you do not take remote orders.)',
          why: 'For distance selling, allergen information must be available before the purchase is completed and when the food is delivered.',
          fix: 'Put allergen information or a clear statement on how to get it on your website, menus and delivery platforms, train phone staff, and label allergy orders so the customer can identify them.',
          sc: {
            basis: 'guidance',
            why: 'Customers ordering remotely need allergen information before they order and need to be able to identify a meal made for them.',
            fix: 'Give allergen information on your website, menus and delivery platforms, train phone staff, and label allergy orders clearly.'
          },
          src: { ew: [['fsaAllergen', 'Section 4.2: Food delivery and takeaway food'], ['sfbb', 'Management: Managing food allergen information (Take away)']], sc: [['cooksafe', 'House Rules: Allergen Management (Communicate with customers)'], ['sfbb', 'Management: Managing food allergen information (Take away). FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'al-free-from', topic: 'Free-from and gluten-free claims', severity: 2, element: 'management', basis: 'guidance',
          q: 'Do you only call dishes "free from" or "gluten-free" when you control the ingredients and can rule out cross-contamination, and tell customers when you cannot?',
          why: 'A free-from claim is a guarantee that the food is suitable for everyone with that allergy or intolerance. Customers also sometimes assume vegan dishes are free from animal allergens, which is not always the case.',
          fix: 'Drop free-from or gluten-free claims you cannot back up, and say clearly when a kitchen cannot provide an allergen-free dish. Use "may contain" statements only after a full risk assessment.',
          sc: {
            why: '"Gluten-free" means 20 mg/kg of gluten or less, and food made where there is a high risk of gluten cross-contamination cannot be labelled gluten-free.',
            fix: 'Only claim gluten-free if you can show the product meets the limit and is protected from cross-contamination. Otherwise remove the claim and tell customers about the risk.'
          },
          src: { ew: [['fsaAllergen', 'Section 3.6: Free-from, gluten-free and vegan claims'], ['sfbb', 'Management: Managing food allergen information']], sc: [['cooksafe', 'House Rules: Allergen Management (Low gluten and gluten free)']] }
        },
        {
          id: 'al-reaction', topic: 'If a customer has a reaction', severity: 2, element: 'management', basis: 'guidance',
          q: 'Do staff know what to do if a customer has a severe allergic reaction: call 999, say it could be anaphylaxis, do not move them, and help them use their adrenaline auto-injector if they have one?',
          why: 'A severe reaction can be life-threatening and minutes matter.',
          fix: 'Put the steps on the staff noticeboard and go through them at induction.',
          src: { ew: [['sfbb', 'Cross-contamination: Food hypersensitivity (What to do if things go wrong)']], sc: [['sfbb', 'Cross-contamination: Food hypersensitivity. FSA guidance for England, Wales and Northern Ireland']] }
        }
      ]
    },
    {
      id: 'documents', file: 'documents.html', title: 'Documents and records',
      h1: 'Documents and records self-audit',
      sfbb: 'SFBB: the pack, the diary and its records', cooksafe: 'CookSafe: Records section',
      summary: 'Registration, your written system, temperature and probe records, training, suppliers, allergen records, pest reports, servicing and illness notes.',
      intro: 'Records are how you show an officer what you do every day. These questions check that the paperwork behind your system exists, is kept up to date and can be found quickly.',
      element: 'management',
      questions: [
        {
          id: 'dc-registered', topic: 'Business registration', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'Is your food business registered with the environmental health team at your local council, including after a change of owner or a significant change?',
          why: 'You must register at least 28 days before you start food operations. A new owner must register, and significant changes must be reported.',
          fix: 'Check with your local council that your registration is current and in the right name. If not, register now.',
          src: { ew: [['sfbb', 'How to use this pack: Registration']], sc: [['fssRegister', 'Food business registration']] }
        },
        {
          id: 'dc-pack', topic: 'System kept on site', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Is {pack} kept at the premises, where staff and an officer can see it?',
          why: 'The pack should always be available at the business so staff can follow it and you can show it.',
          fix: 'Keep the pack in a set place in the kitchen and tell every member of staff where it is.',
          sc: {
            why: 'Your House Rules should be readily understood by your food handling staff and kept up to date at all times, so they need to be at hand.'
          },
          src: { ew: [['sfbb', 'How to use this pack: Who should take charge of the pack?']], sc: [['cooksafe', 'Introduction; House Rules']] }
        },
        {
          id: 'dc-temps', topic: 'Temperature records', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Can you show the temperature checks your system says you make, for fridges, freezers, cooking, cooling and hot holding?',
          why: 'Records show your checks happen as your system says they do, not just on the day of an inspection.',
          fix: 'Decide which checks you record and how often, write that into your system, and keep the sheets or app records together in date order.',
          sc: {
            fix: 'Use the CookSafe Cold Food, Hot Temperature and Hot Holding Records (or the All-in-One Record) at the frequency set in your House Rules.'
          },
          src: { ew: [['sfbb', 'Management: Prove it; Diary: Prove it records']], sc: [['cooksafe', 'Records section; House Rules: Temperature Control (Monitoring)']] }
        },
        {
          id: 'dc-prove-it', topic: 'Proof your methods work', severity: 2, element: 'management', basis: 'guidance',
          q: 'Have you recorded probe checks that prove your methods work, for example that your cooling method or a dish you cook in a different way reaches a safe temperature?',
          why: 'If you use a method that differs from the pack, you need to show it is safe.',
          fix: 'Probe and record the method once (or whenever it changes) on the Prove it records sheet, with the food, time and temperature.',
          sc: {
            why: 'CookSafe expects occasional probe checks even when you monitor by appearance or cooking time.',
            fix: 'Record occasional probe checks on the Hot Temperature Record to confirm your cooking and cooling methods meet your Critical Limits.'
          },
          src: { ew: [['sfbb', 'Management: Prove it; Diary: Prove it records']], sc: [['cooksafe', 'House Rules: Temperature Control (Monitoring without using a thermometer)']] }
        },
        {
          id: 'dc-training', topic: 'Training records', severity: 2, element: 'management', basis: 'guidance', mock: true,
          q: 'Is there a training record for each member of staff showing what they were trained on and when?',
          why: 'A training record shows each person knows the methods for the tasks they do.',
          fix: 'Use the staff training record in the {diary} and update it every time someone is trained or retrained.',
          sc: {
            fix: 'Use the CookSafe individual employee training record and keep copies of any certificates for as long as the person works for you.'
          },
          src: { ew: [['sfbb', 'Management: Training and supervision; Diary: Staff training record']], sc: [['cooksafe', 'House Rules: Training (individual employee training record)']] }
        },
        {
          id: 'dc-contacts', topic: 'Suppliers and contacts list', severity: 3, element: 'management', basis: 'guidance',
          q: 'Do you keep a list of your suppliers and contractors with their contact details, and an emergency contacts list?',
          why: 'When something goes wrong you need to reach the supplier, pest contractor or engineer quickly.',
          fix: 'Fill in the suppliers list and contacts list in the {diary} and update them when you add a supplier.',
          sc: {
            fix: 'Keep a list of suppliers and contractors with contact details alongside your CookSafe records.'
          },
          src: { ew: [['sfbb', 'Diary: Suppliers list, Contacts list; 4-weekly review']], sc: [['cooksafe', 'House Rules: Pest Control; Maintenance']] }
        },
        {
          id: 'dc-invoices', topic: 'Invoices for traceability', severity: 2, element: 'management', basis: 'law', mock: true,
          q: 'Are invoices and receipts kept so that you or an officer can quickly check where a food came from?',
          why: 'Keeping a record of what you bought, who from, the quantity and the date is a legal requirement.',
          fix: 'File invoices by date or by supplier in one place, and keep them at least until the food has been used without problems.',
          sc: {
            basis: 'guidance',
            why: 'Invoices let you trace where a food came from if something goes wrong. SFBB sets this out as a legal requirement in England, Wales and Northern Ireland.'
          },
          src: { ew: [['sfbb', 'Management: Suppliers and contractors; Questions: Do I need to keep lots of daily records?']], sc: [['cooksafe', 'House Rules: Stock Control (traceability)'], ['sfbb', 'Management: Suppliers and contractors. FSA guidance for England, Wales and Northern Ireland']] }
        },
        {
          id: 'dc-allergen-records', topic: 'Allergen records', severity: 1, element: 'management', basis: 'law', mock: true,
          q: 'Are your allergen records (recipes, product specifications, labels) up to date and easy to find for every item on sale?',
          why: 'Allergen information must be accurate and available. Recipes and specifications are where it comes from.',
          fix: 'Keep recipe sheets and product specifications in one folder or system and update them with every recipe or supplier change.',
          src: { ew: [['fsaAllergen', 'Section 5.1: Allergen ingredient recording']], sc: [['cooksafe', 'House Rules: Allergen Management'], ['fssAllergen', 'Managing food allergens']] }
        },
        {
          id: 'dc-pest', topic: 'Pest control records', severity: 2, element: 'management', basis: 'guidance',
          q: 'Are pest checks and any pest contractor reports kept on file, with the actions you took noted?',
          why: 'Records show pests are being watched for and any problem was dealt with.',
          fix: 'Keep contractor reports in date order and note your own checks and actions in the {diary}.',
          src: { ew: [['sfbb', 'Cross-contamination: Pest control (Manage it)']], sc: [['cooksafe', 'House Rules: Pest Control (Pest Control Contractor)']] }
        },
        {
          id: 'dc-probe', topic: 'Probe check records', severity: 2, element: 'management', basis: 'guidance',
          q: 'Are your probe accuracy checks written down with the date and the readings?',
          why: 'A record shows the thermometer behind all your temperature checks is accurate.',
          fix: 'Record each iced and boiling water check, and what you did if a probe was out of range.',
          sc: {
            fix: 'Use the CookSafe Monthly Probe Thermometer Check record.'
          },
          src: { ew: [['sfbb', 'Management: Prove it; Extra checks; Diary: 4-weekly review']], sc: [['cooksafe', 'Records: Monthly Probe Thermometer Check']] }
        },
        {
          id: 'dc-servicing', topic: 'Servicing and repair records', severity: 3, element: 'structure', basis: 'good',
          q: 'Do you keep a note of servicing and repairs for fridges, freezers, cooking equipment, dishwashers and extraction?',
          why: 'Well-maintained equipment keeps food at the right temperature, and records show problems were put right.',
          fix: 'Note repairs and services in the {diary} or a maintenance log, and plan regular servicing.',
          sc: {
            why: 'CookSafe recommends keeping records of equipment servicing as part of your HACCP-based documentation.',
            fix: 'Keep service reports with your CookSafe records and plan regular servicing.'
          },
          src: { ew: [['sfbb', 'Cross-contamination: Maintenance (Manage it)']], sc: [['cooksafe', 'House Rules: Maintenance (Equipment)']] }
        },
        {
          id: 'dc-illness', topic: 'Return to work after illness', severity: 2, element: 'management', basis: 'guidance',
          q: 'When a member of staff returns after diarrhoea or vomiting, do you write down that they were symptom-free for 48 hours before handling food?',
          why: 'A note shows you checked before someone went back to handling food.',
          fix: 'Write it in the {diary}: the date symptoms stopped, the return date, and who checked.',
          sc: {
            fix: 'Use the CookSafe Return to Work Questionnaire and keep it with your records.'
          },
          src: { ew: [['sfbb', 'Cross-contamination: Personal hygiene and fitness to work']], sc: [['cooksafe', 'House Rules: Personal Hygiene (Return to Work Questionnaire)']] }
        }
      ]
    }
  ];

  var DATA = { version: '2026-12-06', sources: SOURCES, nations: NATIONS, elements: ELEMENTS, severity: SEVERITY, sections: SECTIONS };
  if (typeof module === 'object' && module.exports) module.exports = DATA;
  else root.BR_AUDIT_DATA = DATA;
})(typeof self !== 'undefined' ? self : this);
