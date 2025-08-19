#include <cmath>
#include <iostream>
#include <ctime>
#include <map>
#include <set>
#include <cstdio>
#include <vector>
#include <fstream>
#include <cstdlib>  // Для std::atoi и std::atof
#include <sstream>  // Для универсального преобразования через stringstream
#include <windows.h>

using namespace std;

map<long long,set<long long>> g;
map<long long,set<long long>> gr;
vector<char> used;
vector<long long> order, component;

typedef double (*JxFunction)(double, double);
typedef double (*JyFunction)(double, double);


vector <double> mulvm(vector <double>& vec, map<long long, map<long long, double>>& x_rev, long long num_cells, map<long long, set<long long>>& trans_rev)
{
    vector <double> res(num_cells, 0);
    for (long long m = 1; m <= num_cells; m++) //выбор столбца матрицы (строки в обратной)
    {
        if (x_rev.count(m) == 0)
        {
            res[m - 1] = 0;
            continue;
        }
        double sum = 0;
        for (set<long long>::iterator itc = trans_rev[m].begin(); itc != trans_rev[m].end();itc++)//элементы вектора
        {
            sum += vec[*itc - 1] * x_rev[m][*itc];
        }
        res[m - 1] = sum;
    }
    return res;
}

double scpr(vector <double>& v1, vector <double>& v2, long long num_cells)
{
    double res = 0;
    for (long long i = 0; i < num_cells; i++)
    {
        res += v1[i] * v2[i];
    }
    return res;
}


void dfs1 (long long v1) {
	used[v1] = true;
	for (set<long long>::iterator i=g[v1].begin(); i!=g[v1].end(); ++i)
		if (!used[ *i ])
			dfs1 (*i);
	order.push_back (v1);
}

void dfs2 (long long v1) {
	used[v1] = true;
	component.push_back (v1);
	for (set<long long>::iterator i=gr[v1].begin(); i!=gr[v1].end(); ++i)
		if (!used[ *i ])
			dfs2 (*i);
}

int main(int argc, char** argv)
{
    time_t start=time(NULL);

    // Загрузка DLL
    HMODULE hDll = LoadLibrary("my_library.dll");
    if (!hDll) {
        std::cerr << "Failed to load \"my_library.dll\" !" << std::endl;
        return 1;
    }

    // Получаем адреса функций j_x и j_y из DLL
    JxFunction j_x = (JxFunction)GetProcAddress(hDll, "j_x");
    JyFunction j_y = (JyFunction)GetProcAddress(hDll, "j_y");

    if (j_x == NULL || j_y == NULL) {
        std::cerr << "dont find function j_x or j_y in loaded DLL!" << std::endl;
        FreeLibrary(hDll);
        return 1;
    }

    double x0 = atof(argv[1]);
    double y0 = atof(argv[2]);
    double x1 = atof(argv[3]);
    double y1 = atof(argv[4]);

    int iterations = atoi(argv[5]);
    int scan_points = atoi(argv[6]);
    int MAXITER = atoi(argv[7]);
    int MAXITER2 = atoi(argv[8]);
    int Kx = atoi(argv[9]);
    int Ky = atoi(argv[10]);
    
    double L = x1 - x0, H = y0 - y1;
    double ux = L / Kx, uy = L / Ky;


    long long comps=0, num_cells;
    map<long long, long long> global_colors;
    map<long long, set<long long>> trans;
    map<long long, set<long long>> trans_rev;
    for (int it=1; it<=100; it++)
    {

        cout<<"===========ITERATION"<<it<<endl;
        num_cells = Kx * Ky;
        cout << "num_cells" << " " << num_cells << endl;
        comps=0;
        trans.clear();
        trans_rev.clear();
        map<long long, long long> global_colors_new;
        for (long long cell=1; cell<=num_cells; cell++) {
            if (global_colors.count(cell)==1) {
                if (global_colors[cell]==0)
                    continue;
            }
            double xc_0 = x0 + ((cell - 1) % Kx) * ux;
            double yc_0 = y0 - floor((cell - 1) / (Ky)) * uy;
            double dx = double(ux) / scan_points, dy = double(uy) / scan_points;
            for (double i = dx / 2.0; i < ux; i += dx)
            {
                for (double j = dy / 2.0; j < uy; j += dy)
                {
                    double x_new = j_x(xc_0 + i, yc_0 - j);
                    double y_new = j_y(xc_0 + i, yc_0 - j);

                    long long new_cell = 0;
                    if ((x_new <= x0) || (x_new >= x0 + L)) continue;
                    if ((y_new >= y0) || (y_new <= y0 - H)) continue;

                    
                    new_cell = Kx * floor((y0 - y_new) / uy) + ceil((x_new - x0) / ux);
                    if (new_cell >= 1)
                    {
                        if (new_cell <= num_cells) {
                            trans[cell].insert(new_cell);
                            trans_rev[new_cell].insert(cell);

                        }

                    }
                }
            }
        }
        g=trans;
        gr=trans_rev;
        long long n=num_cells;
        used.assign (n+1, false);
        for (long long i=1; i<=n; ++i)
            if (!used[i])
                dfs1 (i);
        used.assign (n+1, false);
        for (long long i=1; i<=n; ++i) {
            long long v1 = order[n-i];
            if (!used[v1]) {
                dfs2 (v1);
                int flag=0;
                if (component.size()==1)
                {
                    long long cll=component.at(0);
                    for (set<long long>::iterator itc=trans[cll].begin(); itc!=trans[cll].end(); itc++ )
                    {
                        if (*itc==cll)
                        {
                            flag=1;
                            break;
                        }
                    }
                }
                if ((component.size()>1) || flag==1)
                {
                    comps++;
                    for (vector<long long>::iterator itc = component.begin(); itc!=component.end(); itc++)
                    {
                        global_colors[*itc]=2;
                    }
                }
                component.clear();
            }
        }
        for (long long i=1; i<=num_cells; i++)
        {
            if (global_colors.count(i)==0)
            {
                long long i0 = (i - 1) / Kx, j0 = (i - 1) % Kx;
                long long i1 = 2 * i0, j1 = 2 * j0;
                long long newKx = Kx * 2;
                long long new_num_cell = i1 * newKx + j1;

                global_colors_new[new_num_cell + 1] = 0;
                global_colors_new[new_num_cell + 2] = 0;
                global_colors_new[new_num_cell + newKx + 1] = 0;
                global_colors_new[new_num_cell + newKx + 2] = 0;
            }
            if (global_colors.count(i)==1)
            {
                if (global_colors[i]==0)
                {
                    long long i0 = (i - 1) / Kx, j0 = (i - 1) % Kx;
                    long long i1 = 2 * i0, j1 = 2 * j0;
                    long long newKx = Kx * 2;
                    long long new_num_cell = i1 * newKx + j1;

                    global_colors_new[new_num_cell + 1] = 0;
                    global_colors_new[new_num_cell + 2] = 0;
                    global_colors_new[new_num_cell + newKx + 1] = 0;
                    global_colors_new[new_num_cell + newKx + 2] = 0;
                    continue;
                }
            }
        }
        if (it==iterations) break;
        ux = ux / 2.0;
        uy = uy / 2.0;
        Kx *= 2;
        Ky *= 2;
        global_colors = global_colors_new;
        used.clear();
        order.clear();

    }
    time_t cr=time(NULL)-start;
    map<long long, map<long long, double>> x;
    map<long long, map<long long, double>> x_rev;
    for (int i=1; i<=num_cells;i++)
    {
        if (global_colors.count(i)==0)
        {
            trans.erase(i);
            trans_rev.erase(i);
            continue;
        }
        if (global_colors[i]==0)
        {
            trans.erase(i);
            trans_rev.erase(i);
            continue;
        }
        for (set<long long>::iterator its=trans[i].begin(); its!=trans[i].end(); its++)
        {
            if (global_colors.count(*its)==0)
            {
                trans[i].erase(*its);
                continue;
            }
            if (global_colors[*its]==0)
            {
                trans[i].erase(*its);
                continue;
            }
            x[i][*its]=1;
        }
        for (set<long long>::iterator its=trans_rev[i].begin(); its!=trans_rev[i].end(); its++)
        {
            if (global_colors.count(*its)==0)
            {
                trans_rev[i].erase(*its);
                continue;
            }
            if (global_colors[*its]==0)
            {
                trans_rev[i].erase(*its);
                continue;
            }
            x_rev[i][*its]=1;
        }
    }
    map<long long, map<long long, double>> x2 = x;
    map<long long, map<long long, double>> x2_rev = x_rev;

    for (int j = 0; j <= MAXITER; j++)
    {
        //cout << "balancing method on iter " << j  + 1 << " / " << MAXITER << endl;
        double sum = 0;
        for (int i = 1; i <= num_cells;i++) {
            if (trans.count(i) == 0) continue;
            for (set<long long>::iterator its = trans[i].begin(); its != trans[i].end(); its++)
            {
                sum += x[i][*its];
            }
        }
        cout << "balancing summ on iter " << j + 1 << " / " << MAXITER  <<  " = " << sum << endl;
       
        for (int i = 1; i <= num_cells;i++) {
            if (trans.count(i) == 0) continue;
            for (set<long long>::iterator its = trans[i].begin(); its != trans[i].end(); its++)
            {
                x[i][*its] = x[i][*its] / sum;
                x_rev[*its][i] = x_rev[*its][i] / sum;
            }
        }

        if (j == MAXITER) break;
       
        for (int i = 1; i <= num_cells; i++) {
            if (trans.count(i) == 0) continue;
            double sum1 = 0;
            double sum2 = 0;
            for (set<long long>::iterator k = trans_rev[i].begin(); k != trans_rev[i].end(); k++)
            {
                if (*k == i) continue;
                sum1 += x_rev[i][*k];
            }
            for (set<long long>::iterator l = trans[i].begin(); l != trans[i].end(); l++)
            {
                if (*l == i) continue;
                sum2 += x[i][*l];
            }
            double sm = sqrt(sum1 / (sum2 +  1e-8));
            for (set<long long>::iterator its = trans[i].begin(); its != trans[i].end(); its++)
            {
                if (i != *its)
                {
                    x[i][*its] = x[i][*its] * sm;
                    x_rev[*its][i] = x_rev[*its][i] * sm;
                }
            }

            sum1 = 0;
            sum2 = 0;
            for (set<long long>::iterator l = trans[i].begin(); l != trans[i].end(); l++)
            {
                if (*l == i) continue;
                sum1 += x[i][*l];
            }
            for (set<long long>::iterator m = trans_rev[i].begin(); m != trans_rev[i].end(); m++)
            {
                if (*m == i) continue;
                sum2 += x_rev[i][*m];
            }
            sm = sqrt(sum1 / (sum2+1e-8));
            for (set<long long>::iterator its = trans_rev[i].begin(); its != trans_rev[i].end(); its++)
            {
                if (i != *its)
                {
                    x[*its][i] = x[*its][i] * sm;
                    x_rev[i][*its] = x_rev[i][*its] * sm;
                }
            }
            
            

        }
    time_t sec = time(NULL) - start;

    // from max entropy
    //Начало алгоритма максимальной энтропии
    vector <double> r(num_cells, 1.0);
    vector <double> prom;
    double maxlambda;
    for (long long i = 0; i < MAXITER2; i++) //Вычисление левого собственного вектора
    {
        prom = mulvm(r, x2_rev, num_cells, trans_rev);
        maxlambda = scpr(r, prom, num_cells) / scpr(r, r, num_cells); //Макс собств значение
        cout << "lambda_max on iter = " << i + 1 << " / " << MAXITER2 << " : " << maxlambda << endl;

        r = mulvm(r, x2_rev, num_cells, trans_rev);
        double vl = sqrt(scpr(r, r, num_cells));
        for (long long j = 0;j < num_cells; j++)
        {
            r[j] = r[j] / vl;
        }

    }

    //vector <double> prom=mulvm(r,x_rev, num_cells, trans_rev);
    //double maxlambda = scpr(r, prom, num_cells)/scpr(r,r,num_cells); //Макс собств значение
    cout << "lambda_max = " << maxlambda << endl;

    ofstream fout, fout2;
    remove("res.txt");
    remove("res2.txt");
    fout.open("res.txt");
    fout2.open("res2.txt");
    double sum1 = 0;
    double sum2 = 0;
    long long counter=0;
    for (long long i=1; i<=num_cells; i++)
    {
        if (global_colors.count(i)==1)
        {

            if (global_colors[i]==2)
            {
                counter+=1;
                double mera=0;
                //double mera2=0;
                for (set<long long>::iterator itc=trans[i].begin(); itc!=trans[i].end(); itc++)
                {
                    if (global_colors.count(*itc)==0) continue;
                    if (global_colors[*itc]==0) continue;
                    mera+=x[i][*itc];
                    //mera2+=x2[i][*itc];
                    if (x[i][*itc] != 0) sum1 += x[i][*itc] * log(x[i][*itc]);
                    else sum1 += 0;
                }
                if (mera != 0) sum2 += mera * log(mera);
                else sum2 += 0;

                double xc_0 = x0 + ((i - 1) % int(Kx)) * ux;
                double yc_0 = y0 - floor((i - 1) / (Ky)) * uy;
                //cout<<mera<<" "<<mera2<<endl;
                fout << xc_0 << " " << yc_0 << " " << mera << endl;
                fout2 << i << " " << mera << endl;
            }
        }
    }
    fout2 << Kx << " " << x0 << " " << y0 << " " << x1 << " " << y1 << " " << iterations << " " << ux << " " << uy << " " << counter << " " << num_cells << " " << comps << " " << sec << " " << log(maxlambda) << " " << (-sum1 + sum2);
    fout2.close();
    fout << Kx << " " << x0 << " " << y0 << " " << x1 << " " << y1 << " " << iterations << " " << ux << " " << uy << " " << counter << " " << num_cells << " " << comps << " " << sec << " " << log(maxlambda) << " " << (-sum1 + sum2);
    fout.close();
    cout << "diametr of cells = (" << ux << " , " << uy << ")" << endl;
    cout << "cells: " << counter << "/" << num_cells << endl;
    cout << "components: " << comps << endl;
    cout << "time all: " << int(sec / 60) << " min " << sec % 60 << " sec" << endl;
    cout << "time cr: " << int(cr / 60) << " min " << cr % 60 << " sec" << endl;
    cout << "log(lambda) " << log(maxlambda) << endl;
    cout << "entropy " << -sum1 + sum2 << endl;
    FreeLibrary(hDll);
    return 0;
}

