#pragma once
// Original Motherlode simulation code. No source, scripts, missions or datasets
// from Pioneer, Endless Sky, Naev or FreeOrion are incorporated here.
// These are foundations, not feature-complete replacements for those games.
#include "Terrain.h"
#include "OrbiterAdapter.h"
#include "MEIAdapter.h"
#include <array>
#include <limits>
#include <map>
#include <string>
#include <set>

namespace Motherlode {
inline uint64_t Mix64(uint64_t n){n=(n^(n>>30))*0xbf58476d1ce4e5b9ULL;n=(n^(n>>27))*0x94d049bb133111ebULL;return n^(n>>31);}
struct Random {
 uint64_t State;
 uint64_t Next(){State+=0x9e3779b97f4a7c15ULL;return Mix64(State);}
 double Unit(){return double(Next()>>11)*(1.0/9007199254740992.0);}
 double Range(double a,double b){return a+(b-a)*Unit();}
};
struct Sector {int32_t X=0,Y=0,Z=0;};
struct SystemAddress {Sector Cell;uint32_t Index=0;};
inline uint64_t SectorSeed(Sector s,uint64_t world){
 return Mix64(world^Mix64(uint32_t(s.X))^Mix64(uint64_t(uint32_t(s.Y))+0x2d358dccaa6c78a5ULL)^Mix64(uint64_t(uint32_t(s.Z))+0x8bb84b93962eacc9ULL));
}
struct Orbit {double RadiusAU=1,Eccentricity=0,Inclination=0,Phase=0,PeriodDays=365.256;};
struct Planet {uint64_t Id=0;double RadiusKm=6371,MassEarth=1;Orbit Path;bool GasGiant=false;uint32_t SurfaceSeed=0;};
struct StarSystem {
 uint64_t Id=0;SystemAddress Address;Vec3 SectorPositionLY;
 double StellarMassSolar=1,TemperatureKelvin=5772;std::vector<Planet> Planets;
};
// Stable lazy generation: querying a distant sector never creates intermediate
// sectors. Save files can store modifications by address, not whole galaxies.
inline std::vector<StarSystem> GenerateSector(Sector cell,uint64_t seed=713){
 Random random{SectorSeed(cell,seed)};const uint32_t count=4+uint32_t(random.Next()%9);
 std::vector<StarSystem> result;result.reserve(count);
 for(uint32_t i=0;i<count;i++){
  StarSystem s;s.Address={cell,i};s.Id=Mix64(SectorSeed(cell,seed)^uint64_t(i+1));
  s.SectorPositionLY={random.Range(0,8),random.Range(0,8),random.Range(0,8)};
  s.StellarMassSolar=std::exp(random.Range(std::log(.1),std::log(2.5)));
  s.TemperatureKelvin=std::clamp(5772*std::pow(s.StellarMassSolar,.5),2400.0,12000.0);
  const uint32_t planets=uint32_t(random.Next()%10);double orbit=random.Range(.08,.35)*std::sqrt(s.StellarMassSolar);
  for(uint32_t p=0;p<planets;p++){
   Planet body;body.Id=Mix64(s.Id^uint64_t(p+1));body.SurfaceSeed=uint32_t(random.Next());
   body.GasGiant=orbit>2&&random.Unit()>.45;
   body.RadiusKm=body.GasGiant?random.Range(18000,75000):random.Range(1400,11000);
   body.MassEarth=std::pow(body.RadiusKm/6371.0,3)*(body.GasGiant?.22:1.0);
   body.Path={orbit,random.Range(0,.18),random.Range(-.08,.08),random.Range(0,2*Pi),365.256*std::sqrt(orbit*orbit*orbit/s.StellarMassSolar)};
   s.Planets.push_back(body);orbit*=random.Range(1.65,2.4);
  }result.push_back(s);
 }return result;
}
inline Vec3 OrbitPositionAU(const Orbit& orbit,double days){
 if(!std::isfinite(days)||!(orbit.PeriodDays>0)||!(orbit.RadiusAU>0)||orbit.Eccentricity<0||orbit.Eccentricity>=.9)return {};
 const double m=std::remainder(orbit.Phase+2*Pi*std::remainder(days,orbit.PeriodDays)/orbit.PeriodDays,2*Pi);
 const auto anomaly=SolveEccentricAnomaly(m,orbit.Eccentricity);if(!anomaly)return {};
 const double e=*anomaly;
 const double x=orbit.RadiusAU*(std::cos(e)-orbit.Eccentricity),y=orbit.RadiusAU*std::sqrt(1-orbit.Eccentricity*orbit.Eccentricity)*std::sin(e);
 return {x,y*std::cos(orbit.Inclination),y*std::sin(orbit.Inclination)};
}

// New generation version: preserve GenerateSector v1 for existing snapshots.
// MEI density thins deterministic candidate systems; Sol is an explicit authored
// system, not implied by a procedural preset. Cell coordinates are galactocentric.
inline std::vector<StarSystem> GenerateGalaxySector(Sector cell,uint64_t seed=713){
 auto candidates=GenerateSector(cell,seed);std::vector<StarSystem> result;
 for(auto s:candidates){
  const Vec3 position{double(cell.X)*8+s.SectorPositionLY.X,double(cell.Y)*8+s.SectorPositionLY.Y,double(cell.Z)*8+s.SectorPositionLY.Z};
  const double density=GalaxyDensityLY(position);
  const double draw=double(MeiHash(seed,cell.X,cell.Y,cell.Z,s.Address.Index)>>11)/9007199254740992.0;
  if(draw<std::min(1.0,density*6))result.push_back(s);
 }return result;
}

enum class Commodity:uint8_t {Food,Water,Ore,Medicine,Electronics,Fuel,Count};
constexpr size_t CommodityCount=size_t(Commodity::Count);
struct Market {
 std::array<int64_t,CommodityCount> Stock{150,300,120,40,30,200};
 std::array<int64_t,CommodityCount> Target{150,300,120,40,30,200};
 std::array<int64_t,CommodityCount> BasePrice{200,80,500,2500,4200,350};
 int64_t Credits=10000000;
 int64_t Price(Commodity c,bool playerBuying)const{
  const size_t i=size_t(c);if(i>=CommodityCount||Target[i]<=0||BasePrice[i]<=0||Stock[i]<0)return 0;
  const double scarcity=std::clamp(double(Target[i])/std::max(1.0,double(Stock[i])),.45,3.0);
  const double price=BasePrice[i]*scarcity*(playerBuying?1.05:.95);
  if(!std::isfinite(price)||price>1e12)return 0;
  return std::max<int64_t>(1,playerBuying?int64_t(std::ceil(price)):int64_t(std::floor(price)));
 }
};
struct Pilot {
 int64_t Credits=100000,Capacity=40,ReservedCargo=0;
 std::array<int64_t,CommodityCount> Cargo{};
 uint64_t Location=0;
 int64_t Occupied()const{int64_t n=ReservedCargo;for(auto c:Cargo){if(c<0||c>1000000)return std::numeric_limits<int64_t>::max();n+=c;}return n;}
};
enum class TradeResult{Ok,Invalid,NoStock,NoCapacity,NoFunds};
// All validation precedes writes. Integer money and conserved inventories make
// replay and save validation independent of frame rate or rendering.
inline TradeResult Trade(Market& m,Pilot& p,Commodity type,int64_t amount,bool buy){
 const size_t i=size_t(type);if(i>=CommodityCount||amount<=0||amount>1000000)return TradeResult::Invalid;
 const int64_t unit=m.Price(type,buy);if(unit<=0)return TradeResult::Invalid;const int64_t cost=unit*amount;
 if(m.Credits<0||p.Credits<0||m.Credits>1000000000000000000LL-cost||p.Credits>1000000000000000000LL-cost)return TradeResult::Invalid;
 if(buy){
  if(m.Stock[i]<amount)return TradeResult::NoStock;
  if(p.Occupied()>p.Capacity-amount)return TradeResult::NoCapacity;
  if(p.Credits<cost)return TradeResult::NoFunds;
  m.Stock[i]-=amount;p.Cargo[i]+=amount;p.Credits-=cost;m.Credits+=cost;
 }else{
  if(p.Cargo[i]<amount)return TradeResult::NoStock;
  if(m.Credits<cost)return TradeResult::NoFunds;
  if(m.Stock[i]>1000000000-amount)return TradeResult::Invalid;
  m.Stock[i]+=amount;p.Cargo[i]-=amount;p.Credits+=cost;m.Credits-=cost;
 }return TradeResult::Ok;
}
enum class MissionState {Offered,Accepted,Completed,Failed};
struct Delivery {
 uint64_t Id=0,Origin=0,Destination=0;int64_t Units=1,Reward=1000,DeadlineDay=10;
 MissionState State=MissionState::Offered;
};
inline bool Accept(Delivery& job,Pilot& pilot,int64_t day,int64_t& issuerCredits){
 if(job.State!=MissionState::Offered||job.Origin!=pilot.Location||day>job.DeadlineDay||job.Units<=0||job.Reward<0||job.Reward>issuerCredits||pilot.Occupied()>pilot.Capacity-job.Units)return false;
 issuerCredits-=job.Reward;pilot.ReservedCargo+=job.Units;job.State=MissionState::Accepted;return true;
}
inline bool Resolve(Delivery& job,Pilot& pilot,int64_t day,int64_t& issuerCredits){
 if(job.State!=MissionState::Accepted||pilot.ReservedCargo<job.Units)return false;
 if(day>job.DeadlineDay){pilot.ReservedCargo-=job.Units;issuerCredits+=job.Reward;job.State=MissionState::Failed;return true;}
 if(pilot.Location!=job.Destination)return false;
 pilot.ReservedCargo-=job.Units;pilot.Credits+=job.Reward;job.State=MissionState::Completed;return true;
}
// Data-oriented civilization research/production foundation. Each tick is one
// simulation day; no actor is required for an offscreen settlement.
struct Civilization {
 uint32_t Id=0;int64_t Treasury=100000,Ore=200,Research=0,Industry=0,Population=1000;
 int64_t ResearchPerDay=10,IndustryPerDay=8;
 std::set<std::string> Technologies;
 struct Project{std::string Id;int64_t Cost=100,Progress=0;};
 std::vector<Project> ResearchQueue,ProductionQueue;
 std::vector<std::string> CompletedProduction;
 void Tick(){
  Research+=std::max<int64_t>(0,ResearchPerDay);Industry+=std::max<int64_t>(0,IndustryPerDay);
  if(!ResearchQueue.empty()){
   auto& p=ResearchQueue.front();const auto spend=std::min(Research,std::max<int64_t>(0,p.Cost-p.Progress));p.Progress+=spend;Research-=spend;
   if(p.Progress>=p.Cost){Technologies.insert(p.Id);ResearchQueue.erase(ResearchQueue.begin());}
  }
  if(!ProductionQueue.empty()){
   auto& p=ProductionQueue.front();const auto spend=std::min({Industry,Ore,std::max<int64_t>(0,p.Cost-p.Progress)});p.Progress+=spend;Industry-=spend;Ore-=spend;
   if(p.Progress>=p.Cost){CompletedProduction.push_back(p.Id);ProductionQueue.erase(ProductionQueue.begin());}
  }
 }
};
enum class Relation {War,Neutral,Trade,Alliance};
struct Diplomacy {
 std::map<std::pair<uint32_t,uint32_t>,Relation> Pairs;
 void Set(uint32_t a,uint32_t b,Relation r){if(a!=b)Pairs[std::minmax(a,b)]=r;}
 Relation Get(uint32_t a,uint32_t b)const{if(a==b)return Relation::Alliance;auto i=Pairs.find(std::minmax(a,b));return i==Pairs.end()?Relation::Neutral:i->second;}
};
}
