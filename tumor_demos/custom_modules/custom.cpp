/*
 * Shared custom module for the three tumor simulation demos.
 *
 * model_mode (user_parameter, int):
 *   1 = spatial growth demo (2D / 3D central tumor cluster, oxygen field)
 *   2 = tumor + T-cell immune demo (directed T-cell migration + damage rules)
 *   3 = drug scheduling demo (time-varying apoptosis rate)
 *
 * The XML config files define all phenotype parameters (cycle, death,
 * mechanics, motility, cell-cell interactions, rules).  This module only
 * handles (i) reproducible initial placement, (ii) time-dependent drug
 * killing, (iii) T-cell chemotaxis toward the tumor centre, and (iv) colours.
 */

#include "./custom.h"
#include <cmath>

static const double PI = 3.14159265358979323846;

static int get_int_param( const std::string& name, int fallback )
{
	if( parameters.ints.find_index( name ) != -1 )
	{ return parameters.ints( name ); }
	return fallback;
}

static double get_double_param( const std::string& name, double fallback )
{
	if( parameters.doubles.find_index( name ) != -1 )
	{ return parameters.doubles( name ); }
	return fallback;
}

static bool is_2D_domain( void )
{
	return default_microenvironment_options.simulate_2D;
}

static void place_tumor_cluster( int n_cells, double radius )
{
	Cell_Definition* pCD = find_cell_definition( "tumor cell" );
	if( pCD == NULL )
	{
		std::cout << "ERROR: cell definition 'tumor cell' not found." << std::endl;
		exit(-1);
	}
	const double golden_angle = PI * ( 3.0 - sqrt( 5.0 ) );

	for( int i = 0; i < n_cells; i++ )
	{
		std::vector<double> position = {0.0, 0.0, 0.0};

		if( is_2D_domain() )
		{
			// Low-discrepancy sunflowers / Vogel spiral in a disk.
			double r = radius * sqrt( ( i + 0.5 ) / (double) n_cells );
			double theta = i * golden_angle;
			position[0] = r * cos( theta );
			position[1] = r * sin( theta );
			position[2] = 0.0;
		}
		else
		{
			// Uniform points in a sphere with rejection to avoid overlap.
			double min_separation = 22.0;
			bool accepted = false;
			for( int attempt = 0; attempt < 2000 && !accepted; attempt++ )
			{
				double u = UniformRandom();
				double r = radius * cbrt( u );
				double cos_phi = 2.0 * UniformRandom() - 1.0;
				double sin_phi = sqrt( 1.0 - cos_phi * cos_phi );
				double theta = 2.0 * PI * UniformRandom();
				position[0] = r * sin_phi * cos( theta );
				position[1] = r * sin_phi * sin( theta );
				position[2] = r * cos_phi;

				accepted = true;
				for( int j = 0; j < (int) (*all_cells).size(); j++ )
				{
					Cell* pOther = (*all_cells)[j];
					if( pOther->type_name != "tumor cell" ) { continue; }
					double dx = pOther->position[0] - position[0];
					double dy = pOther->position[1] - position[1];
					double dz = pOther->position[2] - position[2];
					if( sqrt( dx * dx + dy * dy + dz * dz ) < min_separation )
					{ accepted = false; break; }
				}
			}
		}

		Cell* pC = create_cell( *pCD );
		pC->assign_position( position );
	}
}

static void place_immune_ring( int n_cells, double r_min, double r_max )
{
	if( n_cells <= 0 ) { return; }

	Cell_Definition* pCD = find_cell_definition( "T cell" );
	if( pCD == NULL )
	{
		std::cout << "ERROR: cell definition 'T cell' not found." << std::endl;
		exit(-1);
	}
	const double golden_angle = PI * ( 3.0 - sqrt( 5.0 ) );

	for( int i = 0; i < n_cells; i++ )
	{
		double frac = ( i + 0.5 ) / (double) n_cells;
		double r = sqrt( r_min * r_min + ( r_max * r_max - r_min * r_min ) * frac );
		double theta = i * golden_angle;
		std::vector<double> position = {0.0, 0.0, 0.0};
		position[0] = r * cos( theta );
		position[1] = r * sin( theta );
		position[2] = 0.0;

		Cell* pC = create_cell( *pCD );
		pC->assign_position( position );
	}
}

void create_cell_types( void )
{
	if( parameters.ints.find_index( "random_seed" ) != -1 )
	{ SeedRandom( parameters.ints( "random_seed" ) ); }

	initialize_default_cell_definition();
	cell_defaults.phenotype.secretion.sync_to_microenvironment( &microenvironment );

	cell_defaults.functions.volume_update_function = standard_volume_update_function;
	cell_defaults.functions.update_velocity = standard_update_cell_velocity;

	cell_defaults.functions.update_migration_bias = NULL;
	cell_defaults.functions.update_phenotype = NULL;
	cell_defaults.functions.custom_cell_rule = NULL;
	cell_defaults.functions.contact_function = NULL;
	cell_defaults.functions.add_cell_basement_membrane_interactions = NULL;
	cell_defaults.functions.calculate_distance_to_membrane = NULL;

	initialize_cell_definitions_from_pugixml();
	build_cell_definitions_maps();
	setup_signal_behavior_dictionaries();
	setup_cell_rules();

	cell_defaults.functions.update_phenotype = phenotype_function;
	cell_defaults.functions.custom_cell_rule = custom_function;
	cell_defaults.functions.contact_function = contact_function;

	display_cell_definitions( std::cout );
	return;
}

void setup_microenvironment( void )
{
	initialize_microenvironment();
	return;
}

void setup_tissue( void )
{
	int mode = get_int_param( "model_mode", 1 );
	int n_tumor = get_int_param( "n_tumor_cells", 25 );
	int n_immune = get_int_param( "n_immune_cells", 0 );
	double seed_radius = get_double_param( "seed_radius", 60.0 );
	double ring_inner = get_double_param( "immune_ring_inner", 80.0 );
	double ring_outer = get_double_param( "immune_ring_outer", 150.0 );

	std::cout << "Demo setup: model_mode=" << mode
	          << ", n_tumor_cells=" << n_tumor
	          << ", n_immune_cells=" << n_immune
	          << ", seed_radius=" << seed_radius
	          << std::endl;

	place_tumor_cluster( n_tumor, seed_radius );
	if( mode == 2 )
	{ place_immune_ring( n_immune, ring_inner, ring_outer ); }

	std::cout << "Initial cells placed: " << (*all_cells).size() << std::endl;

	// Optional CSV loading remains available if enabled in the XML config.
	load_cells_from_pugixml();
	set_parameters_from_distributions();
	return;
}

static bool drug_is_active( double time, double start, double interval, double duration )
{
	if( start < 0.0 || interval <= 0.0 || duration <= 0.0 ) { return false; }
	if( time < start ) { return false; }
	if( duration >= interval ) { return true; }
	double phase = fmod( time - start, interval );
	if( phase < 0.0 ) { phase += interval; }
	return phase < duration;
}

void phenotype_function( Cell* pCell, Phenotype& phenotype, double dt )
{
	if( phenotype.death.dead ) { return; }

	int mode = get_int_param( "model_mode", 1 );

	if( mode == 2 && pCell->type_name == "T cell" )
	{
		// Deterministic homing toward the tumour centre at the origin.
		double x = pCell->position[0];
		double y = pCell->position[1];
		double norm = sqrt( x * x + y * y );
		if( norm > 1e-9 )
		{
			phenotype.motility.migration_bias_direction[0] = -x / norm;
			phenotype.motility.migration_bias_direction[1] = -y / norm;
			phenotype.motility.migration_bias_direction[2] = 0.0;
		}
	}

	if( mode == 3 && pCell->type_name == "tumor cell" )
	{
		// Baseline apoptosis plus an on/off drug-induced apoptosis hazard.
		double baseline = get_double_param( "baseline_apoptosis_rate", 5.31667e-5 );
		double kill_rate = get_double_param( "drug_kill_rate", 0.0 );
		double start = get_double_param( "drug_start", 0.0 );
		double interval = get_double_param( "drug_interval", 1440.0 );
		double duration = get_double_param( "drug_duration", 1440.0 );

		double rate = baseline;
		if( drug_is_active( PhysiCell_globals.current_time, start, interval, duration ) )
		{ rate += kill_rate; }

		int apoptosis_index = phenotype.death.find_death_model_index(
			PhysiCell_constants::apoptosis_death_model );
		if( apoptosis_index >= 0 && apoptosis_index < (int) phenotype.death.rates.size() )
		{ phenotype.death.rates[apoptosis_index] = rate; }
	}

	return;
}

void custom_function( Cell* pCell, Phenotype& phenotype, double dt )
{ return; }

void contact_function( Cell* pMe, Phenotype& phenoMe, Cell* pOther, Phenotype& phenoOther, double dt )
{ return; }

std::vector<std::string> my_coloring_function( Cell* pCell )
{
	std::vector<std::string> out( 4, "black" );
	if( pCell->phenotype.death.dead )
	{
		out[0] = "#9e9e9e"; out[1] = "#9e9e9e";
		out[2] = "#9e9e9e"; out[3] = "#9e9e9e";
		return out;
	}
	if( pCell->type_name == "tumor cell" )
	{
		out[0] = "#2c7fb8"; out[1] = "#2c7fb8";
		out[2] = "#2c7fb8"; out[3] = "#2c7fb8";
		return out;
	}
	if( pCell->type_name == "T cell" )
	{
		out[0] = "#d7301f"; out[1] = "#d7301f";
		out[2] = "#d7301f"; out[3] = "#d7301f";
		return out;
	}
	return paint_by_number_cell_coloring( pCell );
}
