/* Runs the four COBOL programs one after the other, the way a job runs its steps. */
#include <stddef.h>
#include <stdio.h>
#include <libcob.h>

extern int NB010 (void);
extern int NB020 (void);
extern int NB030 (void);
extern int NB040 (void);

int main (int argc, char **argv)
{
	int code;
	cob_init (argc, argv);
	code = NB010 ();
	if (code == 0) code = NB020 ();
	if (code == 0) code = NB030 ();
	if (code == 0) code = NB040 ();
	cob_stop_run (code);
}
