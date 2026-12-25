import User from "./_components/User";

function Dashboard() {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen py-2">
      <h1 className="text-4xl font-bold mb-4">Dashboard</h1>
      <User />
    </div>
  );
}

export default Dashboard;
