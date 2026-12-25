import React from "react";

function MainLayout({ children }: { children: React.ReactElement }) {
  return (
    <main>
      {/* Nav Bar*/}
      <div>
        <h1 className="text-2xl text-black">Post Maker</h1>
      </div>
      {children}
      {/* Footer */}
    </main>
  );
}

export default MainLayout;
