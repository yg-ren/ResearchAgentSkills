# Obtain non-interacting energy difference for ground state

import numpy as np
import xml.etree.ElementTree as ET
import re
import sys

#----------------------------------------------------------------------------------------------
# Auxiliary functions to obtain non-interacting energy and energy difference
#----------------------------------------------------------------------------------------------

def non_int(n1, m1, n2, m2, L, xi):
    return np.sqrt(m1**2 + n1*(2*np.pi/(xi*L))**2) + np.sqrt(m2**2 + n2*(2*np.pi/(xi*L))**2)


def non_int_diff(n1, m1, n2, m2, L, xi):
    return np.abs(np.sqrt(m1**2 + n1*(2*np.pi/(xi*L))**2) - np.sqrt(m2**2 + n2*(2*np.pi/(xi*L))**2))

#----------------------------------------------------------------------------------------------
# Parse spectrum.ini.xml to extract masses, L, and xi
#----------------------------------------------------------------------------------------------

def parse_spectrum_xml(xml_path):
    """
    Parse spectrum.ini.xml to extract particle masses, L, and xi.

    Returns:
        masses (dict): Dictionary mapping particle names to masses (with _J0 suffix removed)
        L (float): Lattice size
        xi (float): Anisotropy parameter
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Extract masses and strip _J0 suffix from keys
    masses = {}
    masses_elem = root.find('Masses')
    if masses_elem is not None:
        for elem in masses_elem.findall('elem'):
            key = elem.find('Key').text
            val = float(elem.find('Val').text)
            # Strip _J0 suffix if present
            if key.endswith('_J0'):
                key = key[:-3]
            masses[key] = val

    # Extract L and xi
    L = float(root.find('L').text)
    xi = float(root.find('xi').text)

    return masses, L, xi

#----------------------------------------------------------------------------------------------
# Parse orthog.list to extract operator pairs and their momenta
#----------------------------------------------------------------------------------------------

def parse_orthog_list(orthog_path):
    """
    Parse orthog.list to extract particle pairs and their momentum quantum numbers.

    Returns:
        pairs (list): List of tuples (particle1_name, n1, particle2_name, n2)
    """
    pairs = []

    with open(orthog_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # Split by 'xx' separator
            parts = line.split('xx', 1)
            if len(parts) != 2:
                continue

            # Extract particle name and momentum from each part
            def extract_particle_momentum(op_string):
                # Find patterns such as:
                # "pion_proj0_H0D4A2__002"
                # "pion_proj0_H0C4nm0A2__-102"
                # "pion_proj0_H0C4nnmA2__-1-12"
                #
                # The particle name ends after "proj" and its integer label.
                # Momentum is encoded after "__" as three one-digit components,
                # each of which may have a minus sign.
                particle_match = re.match(r'(.+?_proj\d+)', op_string)
                momentum_match = re.search(
                    r'__((?:-?\d){3})(?=__|$)',
                    op_string
                )

                if particle_match and momentum_match:
                    particle_name = particle_match.group(1)
                    momentum_str = momentum_match.group(1)

                    # Extract the three signed momentum components and calculate n^2
                    momentum_components = re.findall(r'-?\d', momentum_str)
                    if len(momentum_components) == 3:
                        n_squared = sum(
                            int(component)**2
                            for component in momentum_components
                        )
                        return particle_name, n_squared

                return None, None

            particle1, n1 = extract_particle_momentum(parts[0])
            particle2, n2 = extract_particle_momentum(parts[1])

            # Only include pairs where both particles contain "proj"
            if particle1 and particle2 and "proj" in particle1 and "proj" in particle2:
                pairs.append((particle1, n1, particle2, n2))

    return pairs

#----------------------------------------------------------------------------------------------
# Obtain all non-int energies and differences, select the one for minimum non-int energy
#----------------------------------------------------------------------------------------------

def compute_min_energy_diff(pairs, masses, L, xi):
    """
    Compute energy differences for all pairs and return the one with minimum total energy.

    Args:
        pairs (list): List of (particle1_name, n1, particle2_name, n2)
        masses (dict): Dictionary of particle masses
        L (float): Lattice size
        xi (float): Anisotropy parameter

    Returns:
        float: Energy difference for the pair with minimum total non-interacting energy
    """
    min_energy = float('inf')
    min_energy_diff = None

    for particle1, n1, particle2, n2 in pairs:
        # Look up masses
        if particle1 not in masses or particle2 not in masses:
            continue

        m1 = masses[particle1]
        m2 = masses[particle2]

        # Calculate total energy and energy difference
        E_total = non_int(n1, m1, n2, m2, L, xi)
        E_diff = non_int_diff(n1, m1, n2, m2, L, xi)

        # Track minimum
        if E_total < min_energy:
            min_energy = E_total
            min_energy_diff = E_diff

    return min_energy_diff

#----------------------------------------------------------------------------------------------
# Main entry point
#----------------------------------------------------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(
            "Usage: python non_int_E_diff.py "
            "<spectrum.ini.xml> <orthog.list>",
            file=sys.stderr
        )
        sys.exit(1)

    spectrum_xml_path = sys.argv[1]
    orthog_list_path = sys.argv[2]

    # Parse inputs
    masses, L, xi = parse_spectrum_xml(spectrum_xml_path)
    pairs = parse_orthog_list(orthog_list_path)

    if not pairs:
        print(
            "Error: no valid two-particle operators were found "
            "in the orthog list.",
            file=sys.stderr
        )
        sys.exit(1)

    # Compute minimum energy difference
    energy_diff = compute_min_energy_diff(pairs, masses, L, xi)

    if energy_diff is None:
        print(
            "Error: no parsed particle pair has matching masses "
            "in spectrum.ini.xml.",
            file=sys.stderr
        )
        sys.exit(1)

    # Output single float value
    print(energy_diff)
